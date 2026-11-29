from datetime import datetime, timedelta, timezone

import pytest

from backend.app.database import SessionLocal
from backend.app.models import (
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
        db.commit()

        with pytest.raises(ValueError, match="currently held"):
            create_inventory_hold(
                db,
                transaction_id=second_transaction.id,
                buyer_account_id=buyer.id,
            )
    finally:
        db.close()
