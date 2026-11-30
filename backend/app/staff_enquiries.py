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
    BuyerNotification,
    DeveloperOrganizationMembership,
    PropertyChannelPartnerAssignment,
    PropertyListing,
    StaffAuditLog,
    UserAccount,
)

router = APIRouter(prefix="/api/staff/enquiries", tags=["staff enquiries"])

PRIVILEGED_DEVELOPER_ROLES = {"owner", "admin", "inventory_manager"}
ALLOWED_STATUS_TRANSITIONS = {
    "new": {"in_progress"},
    "in_progress": {"closed"},
    "responded": {"closed"},
}


class EnquiryResponseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=2, max_length=4000)


class EnquiryStatusInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["in_progress", "closed"]


def _staff_account(request: Request, db: Session) -> UserAccount:
    account = resolve_session_account(request, db)
    if account.role.strip().casefold() not in {
        "admin", "developer", "channel partner"
    }:
        raise HTTPException(status_code=403, detail="Staff access required.")
    return account


def _enquiry_query(account: UserAccount):
    role = account.role.strip().casefold()
    statement = (
        select(
            BuyerEnquiry,
            PropertyListing,
            DeveloperOrganizationMembership.role,
        )
        .outerjoin(
            PropertyListing,
            PropertyListing.id == BuyerEnquiry.property_listing_id,
        )
        .outerjoin(
            DeveloperOrganizationMembership,
            (
                DeveloperOrganizationMembership.organization_id
                == PropertyListing.developer_organization_id
            )
            & (DeveloperOrganizationMembership.account_id == account.id)
            & (DeveloperOrganizationMembership.status == "active"),
        )
    )

    # Unassigned enquiries are deliberately admin-only.
    if role == "developer":
        statement = statement.where(
            PropertyListing.id.is_not(None),
            DeveloperOrganizationMembership.id.is_not(None),
        )
    elif role == "channel partner":
        assigned = select(PropertyChannelPartnerAssignment.id).where(
            PropertyChannelPartnerAssignment.property_listing_id
            == BuyerEnquiry.property_listing_id,
            PropertyChannelPartnerAssignment.channel_partner_account_id
            == account.id,
            PropertyChannelPartnerAssignment.ended_at.is_(None),
        ).exists()
        statement = statement.where(
            PropertyListing.id.is_not(None),
            assigned,
        )

    return statement


def _can_manage(account: UserAccount, membership_role: str | None) -> bool:
    role = account.role.strip().casefold()
    return (
        role in {"admin", "channel partner"}
        or (
            role == "developer"
            and membership_role in PRIVILEGED_DEVELOPER_ROLES
        )
    )


def _can_view_contact(account: UserAccount, membership_role: str | None) -> bool:
    return _can_manage(account, membership_role)


def _enquiry_data(row, account: UserAccount) -> dict:
    enquiry, listing, membership_role = row
    role = account.role.strip().casefold()
    can_view_contact = _can_view_contact(account, membership_role)

    result = {
        "id": enquiry.id,
        "status": enquiry.status,
        "created_at": enquiry.created_at,
        "updated_at": enquiry.updated_at,
        "staff_response": enquiry.staff_response,
        "responded_at": enquiry.responded_at,
        "property_listing_id": enquiry.property_listing_id,
        "property": {
            "id": listing.id,
            "title": listing.title,
            "city": listing.city,
            "state": listing.state,
        } if listing else None,
        "can_respond": _can_manage(account, membership_role),
    }

    if can_view_contact:
        result["buyer"] = {
            "full_name": enquiry.full_name,
            "email": enquiry.email,
            "phone": enquiry.phone,
            "city": enquiry.city,
            "state": enquiry.state,
            "account_id": enquiry.account_id,
        }

    return result


def _get_scoped_enquiry(db: Session, account: UserAccount, enquiry_id: int):
    row = db.execute(
        _enquiry_query(account)
        .where(BuyerEnquiry.id == enquiry_id)
        .with_for_update(of=BuyerEnquiry)
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Enquiry not found.")
    return row


@router.get("")
def list_staff_enquiries(
    request: Request,
    db: Session = Depends(get_db),
):
    account = _staff_account(request, db)
    rows = db.execute(
        _enquiry_query(account).order_by(
            BuyerEnquiry.created_at.desc(),
            BuyerEnquiry.id.desc(),
        )
    ).all()
    return [_enquiry_data(row, account) for row in rows]


@router.get("/{enquiry_id}")
def get_staff_enquiry(
    enquiry_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    account = _staff_account(request, db)
    return _enquiry_data(
        _get_scoped_enquiry(db, account, enquiry_id),
        account,
    )


@router.post("/{enquiry_id}/respond")
def respond_to_buyer_enquiry(
    enquiry_id: int,
    payload: EnquiryResponseInput,
    request: Request,
    db: Session = Depends(get_db),
):
    account = _staff_account(request, db)
    row = _get_scoped_enquiry(db, account, enquiry_id)
    enquiry, _listing, membership_role = row

    if not _can_manage(account, membership_role):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to respond to this enquiry.",
        )
    if enquiry.status == "closed":
        raise HTTPException(
            status_code=409,
            detail="A closed enquiry cannot receive another response.",
        )

    message = payload.message.strip()
    if len(message) < 2:
        raise HTTPException(
            status_code=422,
            detail="Response must contain at least two non-whitespace characters.",
        )

    previous_status = enquiry.status
    enquiry.staff_response = message
    enquiry.status = "responded"
    enquiry.responded_at = datetime.now(timezone.utc).replace(tzinfo=None)
    enquiry.responded_by_account_id = account.id

    try:
        audit = StaffAuditLog(
            actor_account_id=account.id,
            target_account_id=enquiry.account_id,
            action="buyer_enquiry.responded",
            details={
                "enquiry_id": enquiry.id,
                "property_listing_id": enquiry.property_listing_id,
                "previous_status": previous_status,
                "new_status": "responded",
            },
        )
        db.add(audit)
        db.flush()

        if enquiry.account_id is not None:
            db.add(
                BuyerNotification(
                    account_id=enquiry.account_id,
                    category="enquiry",
                    title="You have a response to your property enquiry",
                    message=f"The property team has responded to enquiry #{enquiry.id}.",
                    target_url="/buyer/journey",
                    event_key=f"buyer_enquiry_response:{audit.id}",
                )
            )

        db.commit()
        db.refresh(enquiry)
    except Exception:
        db.rollback()
        raise

    refreshed = db.execute(
        _enquiry_query(account).where(BuyerEnquiry.id == enquiry.id)
    ).first()
    return _enquiry_data(refreshed, account)


@router.patch("/{enquiry_id}/status")
def update_buyer_enquiry_status(
    enquiry_id: int,
    payload: EnquiryStatusInput,
    request: Request,
    db: Session = Depends(get_db),
):
    account = _staff_account(request, db)
    row = _get_scoped_enquiry(db, account, enquiry_id)
    enquiry, _listing, membership_role = row

    if not _can_manage(account, membership_role):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to update this enquiry.",
        )

    allowed = ALLOWED_STATUS_TRANSITIONS.get(enquiry.status, set())
    if payload.status not in allowed:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Cannot change enquiry status from '{enquiry.status}' "
                f"to '{payload.status}'."
            ),
        )

    previous_status = enquiry.status
    enquiry.status = payload.status

    try:
        db.add(
            StaffAuditLog(
                actor_account_id=account.id,
                target_account_id=enquiry.account_id,
                action="buyer_enquiry.status_changed",
                details={
                    "enquiry_id": enquiry.id,
                    "property_listing_id": enquiry.property_listing_id,
                    "previous_status": previous_status,
                    "new_status": payload.status,
                },
            )
        )
        db.commit()
        db.refresh(enquiry)
    except Exception:
        db.rollback()
        raise

    refreshed = db.execute(
        _enquiry_query(account).where(BuyerEnquiry.id == enquiry.id)
    ).first()
    return _enquiry_data(refreshed, account)
