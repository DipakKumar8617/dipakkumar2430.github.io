
from decimal import Decimal

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from backend.app import payments as payments_module

from backend.app.database import SessionLocal
from backend.app.models import (
    DeveloperOrganization,
    DeveloperOrganizationMembership,
    Booking,
    PaymentAttempt,
    InventoryHold,
    PropertyInventoryItem,
    PropertyListing,
    RealEstateTransaction,
    TransactionEvent,
    UserAccount,
)
from backend.app.transaction_service import (
    create_transaction,
    decide_direct_booking,
)
from backend.app.inventory_hold_service import create_inventory_hold
from backend.app.booking_service import create_booking, confirm_booking_after_capture
from backend.app.payment_service import create_payment_attempt, record_verified_capture


def setup_purchase(db, transaction_type="direct_booking"):
    buyer = UserAccount(
        full_name="Purchase Test Buyer",
        email="purchase-buyer@example.test",
        role="buyer",
        is_active=True,
    )
    admin = UserAccount(
        full_name="Purchase Test Admin",
        email="purchase-admin@example.test",
        role="admin",
        is_active=True,
    )
    listing = PropertyListing(
        title="Purchase Test Property",
        property_type="apartment",
        city="Test City",
        state="Test State",
        price_inr=125000,
        inventory_mode="single",
        availability_status="available",
        is_published=True,
    )
    db.add_all([buyer, admin, listing])
    db.flush()

    inventory = PropertyInventoryItem(
        property_listing_id=listing.id,
        item_type="single",
        price_inr=125000,
        availability_status="available",
    )
    db.add(inventory)
    db.flush()

    transaction = create_transaction(
        db,
        buyer,
        property_listing_id=listing.id,
        inventory_item_id=inventory.id,
        transaction_type=transaction_type,
    )
    db.commit()
    return buyer, admin, listing, inventory, transaction


def test_direct_booking_requires_developer_decision(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        assert transaction.status == "under_review"

        with pytest.raises(PermissionError):
            decide_direct_booking(db, transaction.id, buyer, "approve")

        db.rollback()
        assert db.get(RealEstateTransaction, transaction.id).status == "under_review"
    finally:
        db.close()


def test_admin_approval_moves_direct_booking_to_terms_agreed(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)

        result = decide_direct_booking(db, transaction.id, admin, "approve")
        db.commit()

        assert result.status == "terms_agreed"
        event = db.query(TransactionEvent).filter_by(
            transaction_id=transaction.id,
            event_type="direct_booking_approved",
        ).one()
        assert event.to_status == "terms_agreed"
    finally:
        db.close()


def test_admin_rejection_prevents_booking_approval(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)

        result = decide_direct_booking(db, transaction.id, admin, "reject")
        db.commit()

        assert result.status == "rejected"
        with pytest.raises(ValueError):
            decide_direct_booking(db, transaction.id, admin, "approve")
    finally:
        db.close()


def test_direct_booking_decision_cannot_be_repeated(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        decide_direct_booking(db, transaction.id, admin, "approve")
        db.commit()

        with pytest.raises(ValueError):
            decide_direct_booking(db, transaction.id, admin, "approve")
    finally:
        db.close()


def test_negotiation_cannot_use_direct_booking_decision(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(
            db, "negotiation"
        )
        with pytest.raises(ValueError, match="only for direct bookings"):
            decide_direct_booking(db, transaction.id, admin, "approve")
    finally:
        db.close()


def test_inventory_hold_retry_reuses_same_transaction_hold(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        decide_direct_booking(db, transaction.id, admin, "approve")
        db.commit()

        first = create_inventory_hold(
            db, transaction_id=transaction.id, buyer_account_id=buyer.id
        )
        db.commit()

        retry = create_inventory_hold(
            db, transaction_id=transaction.id, buyer_account_id=buyer.id
        )
        db.commit()

        assert retry.id == first.id
        assert db.query(InventoryHold).filter_by(
            inventory_item_id=inventory.id,
            status="active",
        ).count() == 1
    finally:
        db.close()


def test_hold_cannot_be_reused_by_another_transaction(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, first_transaction = setup_purchase(db)
        decide_direct_booking(db, first_transaction.id, admin, "approve")
        db.commit()

        first_hold = create_inventory_hold(
            db,
            transaction_id=first_transaction.id,
            buyer_account_id=buyer.id,
        )
        db.commit()

        second_transaction = create_transaction(
            db,
            buyer,
            property_listing_id=listing.id,
            inventory_item_id=inventory.id,
            transaction_type="direct_booking",
        )
        decide_direct_booking(db, second_transaction.id, admin, "approve")
        db.commit()

        with pytest.raises(ValueError, match="currently held"):
            create_inventory_hold(
                db,
                transaction_id=second_transaction.id,
                buyer_account_id=buyer.id,
            )
    finally:
        db.close()


def create_developer_membership(
    db, transaction, role="owner", status="active",
    verification_status="verified",
):
    developer = UserAccount(
        full_name="Developer Membership Test",
        email=f"developer-{role}-{status}@example.test",
        role="developer",
        is_active=True,
    )
    db.add(developer)
    db.flush()

    organization = DeveloperOrganization(
        legal_name="Purchase Test Developers Pvt Ltd",
        entity_type="private_limited",
        country_code="IN",
        registered_address="1 Test Road",
        city="Test City",
        state="Test State",
        postal_code="700001",
        contact_email="org@example.test",
        contact_phone="9876543210",
        verification_status=verification_status,
        submitted_by_account_id=developer.id,
    )
    db.add(organization)
    db.flush()

    transaction.developer_organization_id = organization.id

    membership = DeveloperOrganizationMembership(
        organization_id=organization.id,
        account_id=developer.id,
        role=role,
        status=status,
        created_by_account_id=developer.id,
    )
    db.add(membership)
    db.commit()
    return developer, organization, membership


def test_developer_membership_owner_can_approve_direct_booking(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, role="owner"
        )

        result = decide_direct_booking(db, transaction.id, developer, "approve")
        db.commit()

        assert result.status == "terms_agreed"
        assert result.developer_organization_id == organization.id
    finally:
        db.close()


@pytest.mark.parametrize("role", ["viewer"])
def test_read_only_developer_member_cannot_approve(client, role):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, role=role
        )

        with pytest.raises(PermissionError):
            decide_direct_booking(db, transaction.id, developer, "approve")
    finally:
        db.close()


def test_suspended_developer_member_cannot_approve(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, role="owner", status="suspended"
        )

        with pytest.raises(PermissionError):
            decide_direct_booking(db, transaction.id, developer, "approve")
    finally:
        db.close()


@pytest.mark.parametrize(
    "organization_status",
    ["pending_verification", "rejected", "suspended"],
)
def test_unverified_developer_organization_cannot_decide_direct_booking(
    client, organization_status
):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, verification_status=organization_status
        )

        with pytest.raises(PermissionError, match="must be verified"):
            decide_direct_booking(db, transaction.id, developer, "approve")

        db.rollback()
        assert db.get(RealEstateTransaction, transaction.id).status == "under_review"
    finally:
        db.close()


def test_member_of_another_developer_organization_cannot_approve(client):
    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, role="owner"
        )

        other_organization = DeveloperOrganization(
            legal_name="Unrelated Developers Pvt Ltd",
            entity_type="private_limited",
            country_code="IN",
            registered_address="2 Other Road",
            city="Other City",
            state="Other State",
            postal_code="700002",
            contact_email="other@example.test",
            contact_phone="9876543211",
            verification_status="verified",
            submitted_by_account_id=developer.id,
        )
        db.add(other_organization)
        db.flush()

        membership.organization_id = other_organization.id
        db.commit()

        with pytest.raises(PermissionError):
            decide_direct_booking(db, transaction.id, developer, "approve")
    finally:
        db.close()


@pytest.mark.parametrize("role", ["buyer", "developer"])
def test_non_admin_cannot_recover_captured_booking(client, monkeypatch, role):
    db = SessionLocal()
    try:
        account = UserAccount(
            full_name=f"Recovery Test {role}",
            email=f"recovery-{role}@example.test",
            role=role,
            is_active=True,
        )
        db.add(account)
        db.commit()

        monkeypatch.setattr(
            payments_module,
            "resolve_session_account",
            lambda request, session: account,
        )
        request = Request({
            "type": "http",
            "method": "POST",
            "path": "/api/payments/999999/recover-booking",
            "headers": [],
            "query_string": b"",
        })

        with pytest.raises(HTTPException) as exc:
            payments_module.recover_captured_booking(999999, request, db)

        assert exc.value.status_code == 403
        assert "Administrator access" in exc.value.detail
    finally:
        db.close()


def test_admin_passes_recovery_authorization_gate(client, monkeypatch):
    db = SessionLocal()
    try:
        admin = UserAccount(
            full_name="Recovery Test Admin",
            email="recovery-admin@example.test",
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()

        monkeypatch.setattr(
            payments_module,
            "resolve_session_account",
            lambda request, session: admin,
        )
        request = Request({
            "type": "http",
            "method": "POST",
            "path": "/api/payments/999999/recover-booking",
            "headers": [],
            "query_string": b"",
        })

        with pytest.raises(HTTPException) as exc:
            payments_module.recover_captured_booking(999999, request, db)

        # Admin passes the role check; the missing payment is then correctly 404.
        assert exc.value.status_code == 404
    finally:
        db.close()


def test_complete_approved_purchase_journey_requires_verified_capture(client):
    db = SessionLocal()
    try:
        # 1. Buyer requests a direct booking.
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        assert transaction.status == "under_review"

        # 2. The property's authorized developer approves it.
        developer, organization, membership = create_developer_membership(
            db, transaction, role="owner", status="active"
        )
        approved = decide_direct_booking(
            db, transaction.id, developer, "approve"
        )
        db.commit()
        assert approved.status == "terms_agreed"

        # 3. Buyer acquires the inventory hold.
        hold = create_inventory_hold(
            db,
            transaction_id=transaction.id,
            buyer_account_id=buyer.id,
        )
        db.commit()
        assert hold.status == "active"

        # 4. Booking is created only after approval and hold.
        booking = create_booking(
            db,
            transaction_id=transaction.id,
            buyer_account_id=buyer.id,
            inventory_hold_id=hold.id,
        )
        db.commit()
        assert booking.status == "awaiting_payment"
        assert booking.agreed_amount == Decimal("125000.00")

        # 5. Create payment attempt; an uncaptured payment cannot confirm.
        payment = create_payment_attempt(
            db,
            booking_id=booking.id,
            buyer_account_id=buyer.id,
            provider="razorpay",
            idempotency_key="approved-purchase-journey",
        )
        db.commit()
        assert payment.status == "created"

        with pytest.raises(ValueError, match="captured"):
            confirm_booking_after_capture(
                db,
                booking_id=booking.id,
                payment_attempt_id=payment.id,
            )
        db.rollback()

        assert db.get(Booking, booking.id).status == "awaiting_payment"
        assert db.get(PaymentAttempt, payment.id).status == "created"

        # 6. Only an independently verified capture permits confirmation.
        capture = record_verified_capture(
            db,
            payment.id,
            provider_transaction_id="approved-journey-capture",
            amount=Decimal("125000.00"),
            currency="INR",
            provider_payment_id="pay_approved_journey",
        )
        confirmed = confirm_booking_after_capture(
            db,
            booking_id=booking.id,
            payment_attempt_id=payment.id,
        )
        db.commit()

        assert capture.entry_type == "capture"
        assert confirmed.status == "confirmed"
        assert db.get(PaymentAttempt, payment.id).status == "captured"
        assert db.get(InventoryHold, hold.id).status == "converted"
        assert db.get(PropertyInventoryItem, inventory.id).availability_status == "reserved"
        assert db.get(RealEstateTransaction, transaction.id).status == "booked"

    finally:
        db.close()

def test_admin_recovers_captured_booking_and_replay_is_idempotent(client, monkeypatch):
    from starlette.requests import Request
    from backend.app import payments as payments_module

    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, role="owner", status="active"
        )
        decide_direct_booking(db, transaction.id, developer, "approve")
        db.commit()

        hold = create_inventory_hold(
            db, transaction_id=transaction.id, buyer_account_id=buyer.id
        )
        db.commit()

        booking = create_booking(
            db,
            transaction_id=transaction.id,
            buyer_account_id=buyer.id,
            inventory_hold_id=hold.id,
        )
        db.commit()

        payment = create_payment_attempt(
            db,
            booking_id=booking.id,
            buyer_account_id=buyer.id,
            provider="razorpay",
            idempotency_key="admin-recovery-e2e",
        )
        record_verified_capture(
            db,
            payment.id,
            provider_transaction_id="admin-recovery-capture",
            amount=Decimal("125000.00"),
            currency="INR",
            provider_payment_id="pay_admin_recovery",
        )
        db.commit()

        monkeypatch.setattr(
            payments_module,
            "resolve_session_account",
            lambda request, session: admin,
        )
        request = Request({
            "type": "http",
            "method": "POST",
            "path": f"/api/payments/{payment.id}/recover-booking",
            "headers": [],
        })

        result = payments_module.recover_captured_booking(
            payment.id, request, db
        )
        assert result["booking_status"] == "confirmed"
        assert result["payment_status"] == "captured"

        replay = payments_module.recover_captured_booking(
            payment.id, request, db
        )
        assert replay["booking_status"] == "confirmed"
        assert db.get(InventoryHold, hold.id).status == "converted"
    finally:
        db.close()


def test_admin_recovery_rejects_captured_payment_after_hold_expiry(
    client, monkeypatch
):
    from starlette.requests import Request
    from fastapi import HTTPException
    from backend.app import payments as payments_module

    db = SessionLocal()
    try:
        buyer, admin, listing, inventory, transaction = setup_purchase(db)
        developer, organization, membership = create_developer_membership(
            db, transaction, role="owner", status="active"
        )
        decide_direct_booking(db, transaction.id, developer, "approve")
        db.commit()

        hold = create_inventory_hold(
            db, transaction_id=transaction.id, buyer_account_id=buyer.id
        )
        db.commit()

        booking = create_booking(
            db,
            transaction_id=transaction.id,
            buyer_account_id=buyer.id,
            inventory_hold_id=hold.id,
        )
        db.commit()

        payment = create_payment_attempt(
            db,
            booking_id=booking.id,
            buyer_account_id=buyer.id,
            provider="razorpay",
            idempotency_key="expired-hold-recovery-e2e",
        )
        record_verified_capture(
            db,
            payment.id,
            provider_transaction_id="expired-hold-capture",
            amount=Decimal("125000.00"),
            currency="INR",
            provider_payment_id="pay_expired_hold",
        )

        hold.status = "expired"
        db.commit()

        monkeypatch.setattr(
            payments_module,
            "resolve_session_account",
            lambda request, session: admin,
        )
        request = Request({
            "type": "http",
            "method": "POST",
            "path": f"/api/payments/{payment.id}/recover-booking",
            "headers": [],
        })

        with pytest.raises(HTTPException) as exc:
            payments_module.recover_captured_booking(
                payment.id, request, db
            )

        assert exc.value.status_code == 409
        db.refresh(payment)
        db.refresh(booking)
        assert payment.status == "captured"
        assert booking.status == "awaiting_payment"
    finally:
        db.close()
