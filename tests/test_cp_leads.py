from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from backend.app.database import engine
from backend.app.models import (
    BuyerEnquiry,
    CPLead,
    CPLeadActivity,
    CPLeadAssignment,
)
from tests.test_staff_site_visits import _login, _seed

BASE = "/api/channel-partners/leads"
ADMIN = "/api/admin/cp-leads"


def _seed_enquiry(data):
    with Session(engine) as db:
        enquiry = BuyerEnquiry(
            account_id=data["buyer"][0],
            property_listing_id=data["listing_id"],
            full_name="CRM Buyer",
            email="crm-buyer@test.local",
            phone="+919876500001",
            city="Kolkata",
            state="West Bengal",
        )
        db.add(enquiry)
        db.commit()
        return enquiry.id


def test_crm_requires_cp_or_manager_authentication(client):
    data = _seed()
    enquiry_id = _seed_enquiry(data)
    assert client.get(BASE).status_code == 401
    _login(client, "developer", data["developer"][1])
    assert client.get(BASE).status_code == 403
    assert client.post(
        f"{ADMIN}/{enquiry_id}/assign",
        json={"channel_partner_account_id": data["cp"][0]},
    ).status_code == 403


def test_manager_assigns_lead_and_cp_sees_only_owned_leads(client):
    data = _seed()
    enquiry_id = _seed_enquiry(data)
    _login(client, "admin", data["admin"][1])

    assigned = client.post(
        f"{ADMIN}/{enquiry_id}/assign",
        json={"channel_partner_account_id": data["cp"][0], "note": "Inbound lead"},
    )
    assert assigned.status_code == 201, assigned.text
    assert assigned.json()["status"] == "assigned"

    manager_list = client.get(ADMIN)
    assert manager_list.status_code == 200
    assert any(row["enquiry_id"] == enquiry_id for row in manager_list.json())

    _login(client, "channel partner", data["cp"][1])
    leads = client.get(BASE)
    assert leads.status_code == 200, leads.text
    assert [row["id"] for row in leads.json()] == [enquiry_id]
    assert leads.json()[0]["stage"] == "new"

    _login(client, "channel partner", data["other_cp"][1])
    assert client.get(BASE).json() == []
    assert client.get(f"{BASE}/{enquiry_id}").status_code == 404


def test_lifecycle_requires_lost_reason_and_explicit_reactivation(client):
    data = _seed()
    enquiry_id = _seed_enquiry(data)
    _login(client, "admin", data["admin"][1])
    assert client.post(
        f"{ADMIN}/{enquiry_id}/assign",
        json={"channel_partner_account_id": data["cp"][0]},
    ).status_code == 201

    _login(client, "channel partner", data["cp"][1])
    assert client.patch(
        f"{BASE}/{enquiry_id}", json={"stage": "lost"}
    ).status_code == 422

    lost = client.patch(
        f"{BASE}/{enquiry_id}",
        json={"stage": "lost", "lost_reason": "Buyer postponed purchase"},
    )
    assert lost.status_code == 200, lost.text
    assert lost.json()["stage"] == "lost"
    assert lost.json()["lost_reason"] == "Buyer postponed purchase"

    assert client.patch(
        f"{BASE}/{enquiry_id}", json={"stage": "contacted"}
    ).status_code == 422

    reactivated = client.patch(
        f"{BASE}/{enquiry_id}",
        json={"stage": "contacted", "note": "Buyer is ready to revisit"},
    )
    assert reactivated.status_code == 200, reactivated.text
    assert reactivated.json()["stage"] == "contacted"
    assert reactivated.json()["lost_reason"] is None

    events = client.get(f"{BASE}/{enquiry_id}/activities")
    assert events.status_code == 200
    assert [item["event_type"] for item in events.json()] == [
        "assigned", "stage_changed", "reactivated"
    ]


def test_follow_up_is_timezone_normalized_and_notes_are_audited(client):
    data = _seed()
    enquiry_id = _seed_enquiry(data)
    _login(client, "admin", data["admin"][1])
    client.post(
        f"{ADMIN}/{enquiry_id}/assign",
        json={"channel_partner_account_id": data["cp"][0]},
    )
    _login(client, "channel partner", data["cp"][1])

    follow_up = datetime.now(timezone.utc) + timedelta(days=2)
    response = client.patch(
        f"{BASE}/{enquiry_id}",
        json={"follow_up_at": follow_up.isoformat()},
    )
    assert response.status_code == 200, response.text
    assert response.json()["follow_up_at"] is not None
    assert response.json()["follow_up_overdue"] is False

    note = client.post(
        f"{BASE}/{enquiry_id}/activities",
        json={"note": "Discussed budget and preferred area."},
    )
    assert note.status_code == 201, note.text
    events = client.get(f"{BASE}/{enquiry_id}/activities").json()
    assert events[-1]["event_type"] == "note"
    assert events[-1]["note"] == "Discussed budget and preferred area."


def test_reassignment_preserves_owner_history_and_revokes_old_cp_access(client):
    data = _seed()
    enquiry_id = _seed_enquiry(data)
    _login(client, "admin", data["admin"][1])
    first = client.post(
        f"{ADMIN}/{enquiry_id}/assign",
        json={"channel_partner_account_id": data["cp"][0]},
    )
    assert first.status_code == 201, first.text
    second = client.post(
        f"{ADMIN}/{enquiry_id}/assign",
        json={
            "channel_partner_account_id": data["other_cp"][0],
            "note": "Territory reassignment",
        },
    )
    assert second.status_code == 201, second.text
    assert second.json()["status"] == "reassigned"

    history = client.get(f"{ADMIN}/{enquiry_id}/assignments")
    assert history.status_code == 200
    assert len(history.json()) == 2
    assert history.json()[0]["active"] is False
    assert history.json()[1]["active"] is True

    _login(client, "channel partner", data["cp"][1])
    assert client.get(f"{BASE}/{enquiry_id}").status_code == 404
    _login(client, "channel partner", data["other_cp"][1])
    assert client.get(f"{BASE}/{enquiry_id}").status_code == 200

    with Session(engine) as db:
        assert db.query(CPLead).filter_by(enquiry_id=enquiry_id).count() == 1
        assert db.query(CPLeadAssignment).filter_by(enquiry_id=enquiry_id).count() == 2
        assert db.query(CPLeadActivity).filter_by(enquiry_id=enquiry_id).count() == 2
