from backend.app.database import SessionLocal
from backend.app.models import BuyerNotification
from tests.test_buyer_site_visits import (
    create_persisted_listing,
    future_visit_time,
)
from tests.test_buyer_profile import login_with_otp


BASE = "/api/buyer/notifications"


def _create_notification(client):
    listing_id = create_persisted_listing()
    response = client.post(
        f"/api/buyer/site-visits/{listing_id}",
        json={"scheduled_at": future_visit_time()},
    )
    assert response.status_code == 201


def test_buyer_notification_inbox_read_and_unread_lifecycle(client):
    assert client.get(BASE).status_code == 401
    assert client.get(f"{BASE}/unread-count").status_code == 401
    assert client.post(f"{BASE}/read-all").status_code == 401

    login_with_otp(client, "+919876500201")
    _create_notification(client)

    response = client.get(BASE)
    assert response.status_code == 200
    notifications = response.json()["notifications"]
    assert len(notifications) == 1

    notification_id = notifications[0]["id"]
    assert notifications[0]["category"] == "site_visit"
    assert notifications[0]["is_read"] is False
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 1

    response = client.post(f"{BASE}/{notification_id}/read")
    assert response.status_code == 200
    assert response.json()["is_read"] is True
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 0

    _create_notification(client)
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 1

    response = client.post(f"{BASE}/read-all")
    assert response.status_code == 200
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 0


def test_buyer_notifications_are_isolated_between_accounts(client):
    login_with_otp(client, "+919876500202")
    _create_notification(client)

    first_notifications = client.get(BASE).json()["notifications"]
    assert len(first_notifications) == 1
    first_id = first_notifications[0]["id"]

    client.cookies.clear()
    login_with_otp(client, "+919876500203")
    _create_notification(client)

    second_notifications = client.get(BASE).json()["notifications"]
    assert len(second_notifications) == 1
    assert second_notifications[0]["id"] != first_id

    assert client.post(f"{BASE}/{first_id}/read").status_code == 404
    assert client.get(f"{BASE}/unread-count").json()["unread_count"] == 1

    with SessionLocal() as db:
        first = db.get(BuyerNotification, first_id)
        assert first is not None
        assert first.is_read is False



def test_buyer_dashboard_notification_bell_and_badge_wiring():
    from pathlib import Path

    html = (
        Path(__file__).resolve().parents[1] / "buyer-dashboard.html"
    ).read_text(encoding="utf-8")

    assert 'id="buyerNotificationBell"' in html
    assert 'id="buyerNotificationBadge"' in html
    assert 'id="buyerNotificationsList"' in html
    assert 'id="buyerNotificationsReadAll"' in html
    assert '"/api/buyer/notifications/unread-count"' in html
    assert '"/api/buyer/notifications/read-all"' in html
    assert '"/api/buyer/notifications/" + encodeURIComponent(item.id) + "/read"' in html
