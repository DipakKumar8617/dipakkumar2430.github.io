from sqlalchemy.orm import Session

from backend.app.database import engine
from backend.app.models import (
    BuyerEnquiry,
    BuyerNotification,
    StaffAuditLog,
)
from tests.test_staff_site_visits import _login, _seed

BASE_URL = "/api/staff/enquiries"


def _create_enquiry(data):
    with Session(engine) as db:
        enquiry = BuyerEnquiry(
            account_id=data["buyer"][0],
            property_listing_id=data["listing_id"],
            full_name="Private Buyer",
            email="buyer@staff.test",
            phone="+919876543215",
            city="Kolkata",
            state="West Bengal",
            status="new",
        )
        db.add(enquiry)
        db.commit()
        db.refresh(enquiry)
        return enquiry.id


def test_staff_enquiry_requires_staff_authentication(client):
    assert client.get(BASE_URL).status_code == 401

    data = _seed()
    from tests.test_buyer_profile import login_with_otp
    login_with_otp(client, "+919876543215")
    assert client.get(BASE_URL).status_code == 403


def test_admin_can_respond_and_buyer_sees_response_and_notification(client):
    data = _seed()
    enquiry_id = _create_enquiry(data)

    _login(client, "admin", data["admin"][1])
    response = client.post(
        f"{BASE_URL}/{enquiry_id}/respond",
        json={"message": "Thank you. Our property team will contact you shortly."},
    )
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "responded"
    assert response.json()["can_respond"] is True

    with Session(engine) as db:
        enquiry = db.get(BuyerEnquiry, enquiry_id)
        assert enquiry.staff_response.startswith("Thank you.")
        assert enquiry.responded_at is not None
        assert enquiry.responded_by_account_id == data["admin"][0]

        notification = db.query(BuyerNotification).filter_by(
            account_id=data["buyer"][0],
            category="enquiry",
        ).one()
        assert notification.event_key.startswith("buyer_enquiry_response:")

        audit = db.query(StaffAuditLog).filter_by(
            action="buyer_enquiry.responded",
        ).one()
        assert audit.details["enquiry_id"] == enquiry_id

    client.cookies.clear()
    client.post(
        "/api/auth/password/login",
        json={
            "identifier": data["buyer"][1],
            "password": "StrongAdminPass123!",
        },
    )
    history = client.get("/api/buyer/enquiries/mine")
    assert history.status_code == 200
    item = next(row for row in history.json() if row["id"] == enquiry_id)
    assert item["status"] == "responded"
    assert item["staff_response"].startswith("Thank you.")
    assert item["responded_at"] is not None


def test_developer_viewer_cannot_respond_or_view_buyer_contact(client):
    data = _seed()
    enquiry_id = _create_enquiry(data)

    _login(client, "developer", data["viewer"][1])
    rows = client.get(BASE_URL).json()
    item = next(row for row in rows if row["id"] == enquiry_id)

    assert item["can_respond"] is False
    assert "buyer" not in item
    assert "buyer@staff.test" not in str(item)

    response = client.post(
        f"{BASE_URL}/{enquiry_id}/respond",
        json={"message": "We will contact you."},
    )
    assert response.status_code == 403


def test_invalid_enquiry_transition_is_rejected(client):
    data = _seed()
    enquiry_id = _create_enquiry(data)

    _login(client, "admin", data["admin"][1])
    response = client.patch(
        f"{BASE_URL}/{enquiry_id}/status",
        json={"status": "closed"},
    )
    assert response.status_code == 409


def test_closed_enquiry_cannot_receive_response(client):
    data = _seed()
    enquiry_id = _create_enquiry(data)

    _login(client, "admin", data["admin"][1])
    started = client.patch(
        f"{BASE_URL}/{enquiry_id}/status",
        json={"status": "in_progress"},
    )
    assert started.status_code == 200

    closed = client.patch(
        f"{BASE_URL}/{enquiry_id}/status",
        json={"status": "closed"},
    )
    assert closed.status_code == 200

    response = client.post(
        f"{BASE_URL}/{enquiry_id}/respond",
        json={"message": "This should not be accepted."},
    )
    assert response.status_code == 409
