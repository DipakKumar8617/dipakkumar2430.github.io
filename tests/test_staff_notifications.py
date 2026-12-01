from sqlalchemy.orm import Session

from backend.app.database import engine
from backend.app.models import StaffNotification
from tests.test_staff_site_visits import _login, _seed

BASE = "/api/staff/notifications"


def _add_notifications(data):
    with Session(engine) as db:
        db.add_all([
            StaffNotification(
                account_id=account_id,
                category="enquiry",
                title="Test notification",
                message="A buyer submitted an enquiry.",
                event_key=f"staff_test:{account_id}",
            )
            for account_id in {
                data["admin"][0],
                data["developer"][0],
                data["viewer"][0],
                data["cp"][0],
            }
        ])
        db.commit()


def test_staff_inbox_requires_staff_authentication(client):
    assert client.get(BASE).status_code == 401

    data = _seed()
    from tests.test_buyer_profile import login_with_otp
    login_with_otp(client, "+919876543215")
    assert client.get(BASE).status_code == 403


def test_notifications_are_account_owned_and_read_independently(client):
    data = _seed()
    _add_notifications(data)

    _login(client, "admin", data["admin"][1])
    admin_rows = client.get(BASE).json()
    assert len(admin_rows) == 1
    notification_id = admin_rows[0]["id"]

    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 1

    client.cookies.clear()
    _login(client, "developer", data["developer"][1])

    developer_rows = client.get(BASE).json()
    assert len(developer_rows) == 1
    assert developer_rows[0]["id"] != notification_id

    assert client.patch(f"{BASE}/{notification_id}/read").status_code == 404

    developer_id = developer_rows[0]["id"]
    assert client.patch(f"{BASE}/{developer_id}/read").status_code == 200
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 0

    client.cookies.clear()
    _login(client, "admin", data["admin"][1])

    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 1
    assert client.patch(f"{BASE}/{notification_id}/read").status_code == 200
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 0


def test_mark_all_read_only_updates_current_account(client):
    data = _seed()
    _add_notifications(data)

    _login(client, "admin", data["admin"][1])
    response = client.patch(f"{BASE}/read-all")
    assert response.status_code == 200
    assert response.json()["updated"] == 1
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 0

    client.cookies.clear()
    _login(client, "developer", data["developer"][1])
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 1


def test_developer_and_channel_partner_receive_property_notifications(client):
    data = _seed()

    with Session(engine) as db:
        from backend.app.staff_notifications import notify_staff_for_property

        created = notify_staff_for_property(
            db,
            data["listing_id"],
            category="site_visit",
            title="New site visit request",
            message="A buyer requested a site visit.",
            target_url="/dashboard",
            event_key="staff_test_property_event",
        )
        db.commit()
        assert created == 4

        rows = db.query(StaffNotification).filter(
            StaffNotification.event_key.like("staff_test_property_event:%")
        ).all()
        recipients = {row.account_id for row in rows}

        assert recipients == {
            data["admin"][0],
            data["developer"][0],
            data["viewer"][0],
            data["cp"][0],
        }

        # Replaying the same event must not create duplicates.
        repeated = notify_staff_for_property(
            db,
            data["listing_id"],
            category="site_visit",
            title="New site visit request",
            message="A buyer requested a site visit.",
            target_url="/dashboard",
            event_key="staff_test_property_event",
        )
        db.commit()
        assert repeated == 0
