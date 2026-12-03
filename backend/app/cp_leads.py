from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth_dependencies import resolve_session_account
from .database import get_db
from .models import (
    BuyerEnquiry,
    CPLead,
    CPLeadActivity,
    CPLeadAssignment,
    PropertyListing,
    UserAccount,
)

router = APIRouter(prefix="/api/channel-partners/leads", tags=["CP Lead CRM"])
admin_router = APIRouter(prefix="/api/admin/cp-leads", tags=["CP Lead CRM Admin"])

STAGES = {
    "new", "contacted", "qualified", "site_visit",
    "negotiation", "converted", "lost",
}
TRANSITIONS = {
    "new": {"contacted", "qualified", "lost"},
    "contacted": {"qualified", "site_visit", "negotiation", "lost"},
    "qualified": {"contacted", "site_visit", "negotiation", "lost"},
    "site_visit": {"qualified", "negotiation", "lost"},
    "negotiation": {"site_visit", "converted", "lost"},
    "converted": set(),
    "lost": {"contacted", "qualified"},
}
MANAGER_ROLES = {"admin"}


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _as_db_datetime(value: datetime | None):
    if value is None:
        return None
    if value.tzinfo is None:
        raise HTTPException(
            status_code=422,
            detail="follow_up_at must include a timezone offset.",
        )
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def _require_cp(request: Request, db: Session) -> UserAccount:
    account = resolve_session_account(request, db)
    if str(account.role or "").strip().casefold() != "channel partner":
        raise HTTPException(status_code=403, detail="Channel Partner access required.")
    return account


def _require_manager(request: Request, db: Session) -> UserAccount:
    account = resolve_session_account(request, db)
    if str(account.role or "").strip().casefold() not in MANAGER_ROLES:
        raise HTTPException(status_code=403, detail="CRM manager access required.")
    return account


class LeadUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    stage: Literal[
        "new", "contacted", "qualified", "site_visit",
        "negotiation", "converted", "lost",
    ] | None = None
    follow_up_at: datetime | None = None
    lost_reason: str | None = Field(default=None, max_length=1000)
    note: str | None = Field(default=None, max_length=4000)


class LeadNote(BaseModel):
    model_config = ConfigDict(extra="forbid")
    note: str = Field(min_length=2, max_length=4000)


class LeadAssignmentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    channel_partner_account_id: int = Field(gt=0)
    note: str | None = Field(default=None, max_length=1000)


def _active_lead(db: Session, account: UserAccount, enquiry_id: int):
    row = db.execute(
        select(CPLead, BuyerEnquiry, PropertyListing, CPLeadAssignment)
        .join(BuyerEnquiry, BuyerEnquiry.id == CPLead.enquiry_id)
        .outerjoin(PropertyListing, PropertyListing.id == BuyerEnquiry.property_listing_id)
        .join(CPLeadAssignment, CPLeadAssignment.enquiry_id == BuyerEnquiry.id)
        .where(
            CPLead.enquiry_id == enquiry_id,
            CPLeadAssignment.channel_partner_account_id == account.id,
            CPLeadAssignment.ended_at.is_(None),
        )
        .with_for_update()
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return row


def _lead_data(lead: CPLead, enquiry: BuyerEnquiry, listing: PropertyListing | None):
    now = _now()
    return {
        "id": enquiry.id,
        "lead_id": lead.id,
        "stage": lead.stage,
        "follow_up_at": lead.follow_up_at,
        "follow_up_overdue": lead.follow_up_at is not None and lead.follow_up_at < now,
        "lost_reason": lead.lost_reason,
        "created_at": enquiry.created_at,
        "updated_at": lead.updated_at,
        "buyer": {
            "full_name": enquiry.full_name,
            "email": enquiry.email,
            "phone": enquiry.phone,
            "city": enquiry.city,
            "state": enquiry.state,
            "account_id": enquiry.account_id,
        },
        "property": {
            "id": listing.id,
            "title": listing.title,
            "city": listing.city,
            "state": listing.state,
        } if listing else None,
    }


def _activity(
    db: Session, *, enquiry_id: int, actor_id: int, event_type: str,
    assignment_id: int | None = None, previous_stage: str | None = None,
    new_stage: str | None = None, note: str | None = None,
    follow_up_at: datetime | None = None,
):
    db.add(CPLeadActivity(
        enquiry_id=enquiry_id,
        assignment_id=assignment_id,
        actor_account_id=actor_id,
        event_type=event_type,
        previous_stage=previous_stage,
        new_stage=new_stage,
        note=note,
        follow_up_at=follow_up_at,
    ))


@router.get("")
def list_my_leads(request: Request, db: Session = Depends(get_db)):
    account = _require_cp(request, db)
    rows = db.execute(
        select(CPLead, BuyerEnquiry, PropertyListing)
        .join(BuyerEnquiry, BuyerEnquiry.id == CPLead.enquiry_id)
        .outerjoin(PropertyListing, PropertyListing.id == BuyerEnquiry.property_listing_id)
        .join(CPLeadAssignment, CPLeadAssignment.enquiry_id == BuyerEnquiry.id)
        .where(
            CPLeadAssignment.channel_partner_account_id == account.id,
            CPLeadAssignment.ended_at.is_(None),
        )
        .order_by(CPLead.follow_up_at.asc(), BuyerEnquiry.created_at.desc())
    ).all()
    return [_lead_data(*row) for row in rows]


@router.get("/{enquiry_id}")
def get_my_lead(enquiry_id: int, request: Request, db: Session = Depends(get_db)):
    account = _require_cp(request, db)
    return _lead_data(*_active_lead(db, account, enquiry_id)[:3])


@router.get("/{enquiry_id}/activities")
def list_lead_activities(
    enquiry_id: int, request: Request, db: Session = Depends(get_db)
):
    account = _require_cp(request, db)
    _lead, _enquiry, _listing, assignment = _active_lead(db, account, enquiry_id)
    rows = db.scalars(
        select(CPLeadActivity)
        .where(CPLeadActivity.enquiry_id == enquiry_id)
        .order_by(CPLeadActivity.created_at.asc(), CPLeadActivity.id.asc())
    ).all()
    return [{
        "id": item.id,
        "event_type": item.event_type,
        "actor_account_id": item.actor_account_id,
        "assignment_id": item.assignment_id,
        "previous_stage": item.previous_stage,
        "new_stage": item.new_stage,
        "note": item.note,
        "follow_up_at": item.follow_up_at,
        "created_at": item.created_at,
    } for item in rows]


@router.post("/{enquiry_id}/activities", status_code=201)
def add_lead_note(
    enquiry_id: int, payload: LeadNote, request: Request,
    db: Session = Depends(get_db),
):
    account = _require_cp(request, db)
    _lead, _enquiry, _listing, assignment = _active_lead(db, account, enquiry_id)
    note = payload.note.strip()
    if len(note) < 2:
        raise HTTPException(status_code=422, detail="Note is too short.")
    _activity(
        db, enquiry_id=enquiry_id, actor_id=account.id,
        assignment_id=assignment.id, event_type="note", note=note,
    )
    db.commit()
    return {"status": "recorded", "enquiry_id": enquiry_id}


@router.patch("/{enquiry_id}")
def update_my_lead(
    enquiry_id: int, payload: LeadUpdate, request: Request,
    db: Session = Depends(get_db),
):
    account = _require_cp(request, db)
    lead, _enquiry, _listing, assignment = _active_lead(db, account, enquiry_id)
    fields = payload.model_fields_set

    if "stage" in fields and payload.stage is not None and payload.stage != lead.stage:
        if payload.stage not in TRANSITIONS[lead.stage]:
            raise HTTPException(
                status_code=409,
                detail=f"Cannot move lead from '{lead.stage}' to '{payload.stage}'.",
            )
        if payload.stage == "lost":
            reason = (payload.lost_reason or "").strip()
            if not reason:
                raise HTTPException(status_code=422, detail="lost_reason is required when marking a lead lost.")
            lead.lost_reason = reason
        elif lead.stage == "lost":
            note = (payload.note or "").strip()
            if not note:
                raise HTTPException(status_code=422, detail="A reactivation note is required.")
            lead.lost_reason = None

        previous = lead.stage
        lead.stage = payload.stage
        _activity(
            db, enquiry_id=enquiry_id, actor_id=account.id,
            event_type="reactivated" if previous == "lost" else "stage_changed",
            assignment_id=assignment.id,
            previous_stage=previous, new_stage=lead.stage,
            note=(payload.note or payload.lost_reason or "").strip() or None,
        )

    if "lost_reason" in fields and lead.stage != "lost":
        raise HTTPException(status_code=422, detail="lost_reason is only valid for a lost lead.")

    if "follow_up_at" in fields:
        follow_up = _as_db_datetime(payload.follow_up_at)
        lead.follow_up_at = follow_up
        _activity(
            db, enquiry_id=enquiry_id, actor_id=account.id,
            event_type="follow_up_scheduled" if follow_up else "follow_up_cleared",
            assignment_id=assignment.id,
            follow_up_at=follow_up,
        )

    if payload.note and "stage" not in fields:
        note = payload.note.strip()
        if len(note) < 2:
            raise HTTPException(status_code=422, detail="Note is too short.")
        _activity(
            db, enquiry_id=enquiry_id, actor_id=account.id,
            assignment_id=assignment.id, event_type="note", note=note,
        )

    lead.updated_at = _now()
    db.commit()
    db.refresh(lead)
    return _lead_data(lead, _enquiry, _listing)


@admin_router.get("")
def list_crm_leads(request: Request, db: Session = Depends(get_db)):
    _require_manager(request, db)
    rows = db.execute(
        select(BuyerEnquiry, CPLead, CPLeadAssignment, UserAccount)
        .outerjoin(CPLead, CPLead.enquiry_id == BuyerEnquiry.id)
        .outerjoin(
            CPLeadAssignment,
            (CPLeadAssignment.enquiry_id == BuyerEnquiry.id)
            & CPLeadAssignment.ended_at.is_(None),
        )
        .outerjoin(
            UserAccount,
            UserAccount.id == CPLeadAssignment.channel_partner_account_id,
        )
        .order_by(BuyerEnquiry.created_at.desc(), BuyerEnquiry.id.desc())
    ).all()
    return [{
        "enquiry_id": enquiry.id,
        "buyer_name": enquiry.full_name,
        "buyer_email": enquiry.email,
        "property_listing_id": enquiry.property_listing_id,
        "stage": lead.stage if lead else None,
        "channel_partner_account_id": assignment.channel_partner_account_id if assignment else None,
        "channel_partner_name": partner.full_name if partner else None,
        "assigned_at": assignment.assigned_at if assignment else None,
    } for enquiry, lead, assignment, partner in rows]


@admin_router.post("/{enquiry_id}/assign", status_code=201)
def assign_crm_lead(
    enquiry_id: int, payload: LeadAssignmentInput, request: Request,
    db: Session = Depends(get_db),
):
    manager = _require_manager(request, db)
    enquiry = db.scalar(
        select(BuyerEnquiry).where(BuyerEnquiry.id == enquiry_id).with_for_update()
    )
    if enquiry is None:
        raise HTTPException(status_code=404, detail="Enquiry not found.")

    partner = db.get(UserAccount, payload.channel_partner_account_id)
    if partner is None or not partner.is_active or str(partner.role or "").strip().casefold() != "channel partner":
        raise HTTPException(status_code=422, detail="An active Channel Partner account is required.")

    active = db.scalar(
        select(CPLeadAssignment)
        .where(
            CPLeadAssignment.enquiry_id == enquiry_id,
            CPLeadAssignment.ended_at.is_(None),
        )
        .with_for_update()
    )
    if active and active.channel_partner_account_id == partner.id:
        raise HTTPException(status_code=409, detail="Lead is already assigned to this Channel Partner.")

    now = _now()
    event_type = "reassigned" if active else "assigned"
    if active:
        active.ended_at = now
        active.ended_by_account_id = manager.id

    lead = db.scalar(select(CPLead).where(CPLead.enquiry_id == enquiry_id))
    if lead is None:
        lead = CPLead(enquiry_id=enquiry_id, stage="new")
        db.add(lead)
        db.flush()

    assignment = CPLeadAssignment(
        enquiry_id=enquiry_id,
        channel_partner_account_id=partner.id,
        assigned_by_account_id=manager.id,
    )
    db.add(assignment)
    db.flush()
    _activity(
        db, enquiry_id=enquiry_id, actor_id=manager.id,
        assignment_id=assignment.id, event_type=event_type,
        note=(payload.note or "").strip() or None,
    )
    db.commit()
    return {
        "enquiry_id": enquiry_id,
        "assignment_id": assignment.id,
        "channel_partner_account_id": partner.id,
        "stage": lead.stage,
        "status": event_type,
    }


@admin_router.get("/{enquiry_id}/assignments")
def list_assignment_history(
    enquiry_id: int, request: Request, db: Session = Depends(get_db)
):
    _require_manager(request, db)
    if db.get(BuyerEnquiry, enquiry_id) is None:
        raise HTTPException(status_code=404, detail="Enquiry not found.")
    rows = db.scalars(
        select(CPLeadAssignment)
        .where(CPLeadAssignment.enquiry_id == enquiry_id)
        .order_by(CPLeadAssignment.assigned_at.asc(), CPLeadAssignment.id.asc())
    ).all()
    return [{
        "id": item.id,
        "channel_partner_account_id": item.channel_partner_account_id,
        "assigned_by_account_id": item.assigned_by_account_id,
        "assigned_at": item.assigned_at,
        "ended_at": item.ended_at,
        "ended_by_account_id": item.ended_by_account_id,
        "active": item.ended_at is None,
    } for item in rows]

