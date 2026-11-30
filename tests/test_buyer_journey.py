from types import SimpleNamespace

from backend.app import buyer as buyer_module
from backend.app.database import SessionLocal
from backend.app.booking_service import create_booking
from backend.app.payment_service import create_payment_attempt, record_verified_capture
from tests.test_transaction_lifecycle_e2e import create_lifecycle_records


def test_buyer_journey_shows_capture_without_claiming_booking_confirmation(
    client, monkeypatch
):
    db = SessionLocal()
    try:
        buyer, listing, inventory, hold, transaction = create_lifecycle_records(db)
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
            idempotency_key="buyer-journey-capture-test",
        )
        db.commit()

        record_verified_capture(
            db,
            payment.id,
            provider_transaction_id="buyer-journey-capture-001",
            amount=payment.amount,
            currency="INR",
            provider_payment_id="pay_buyer_journey_capture",
        )
        db.commit()
        buyer_id = buyer.id
    finally:
        db.close()

    monkeypatch.setattr(
        buyer_module,
        "resolve_session_account",
        lambda request, db: SimpleNamespace(id=buyer_id, role="buyer"),
    )

    response = client.get("/api/buyer/journey")
    assert response.status_code == 200, response.text
    rows = response.json()
    assert len(rows) == 1
    assert rows[0]["booking"]["status"] == "awaiting_payment"
    assert rows[0]["payment"]["status"] == "captured"
    assert "provider_payment_id" not in rows[0]["payment"]

    # A different authenticated buyer must not see this purchase.
    monkeypatch.setattr(
        buyer_module,
        "resolve_session_account",
        lambda request, db: SimpleNamespace(id=buyer_id + 100000, role="buyer"),
    )
    assert client.get("/api/buyer/journey").json() == []


def test_buyer_journey_rejects_unauthenticated_and_non_buyer_access(
    client, monkeypatch
):
    assert client.get("/api/buyer/journey").status_code == 401

    monkeypatch.setattr(
        buyer_module,
        "resolve_session_account",
        lambda request, db: SimpleNamespace(id=1, role="admin"),
    )
    assert client.get("/api/buyer/journey").status_code == 403
