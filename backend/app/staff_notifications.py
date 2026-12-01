from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from .auth_dependencies import resolve_session_account
from .database import get_db
from .models import (
    DeveloperOrganizationMembership,
    PropertyChannelPartnerAssignment,
    PropertyListing,
    StaffNotification,
    UserAccount,
)

router = APIRouter(prefix="/api/staff/notifications", tags=["staff notifications"])
STAFF_ROLES = {"admin", "administrator", "platform_admin", "platform admin", "developer", "channel partner"}


def _role(account: UserAccount) -> str:
    return str(account.role or "").strip().casefold().replace("_", " ")


def _staff_account(request: Request, db: Session) -> UserAccount:
    account = resolve_session_account(request, db)
    if _role(account) not in STAFF_ROLES:
        raise HTTPException(status_code=403, detail="Staff access required.")
    return account


def _insert_for_recipients(
    db: Session,
    recipient_ids: set[int],
    *,
    category: str,
    title: str,
    message: str,
    target_url: str | None,
    event_key: str,
    property_listing_id: int | None = None,
    organization_id: int | None = None,
) -> int:
    created = 0
    for account_id in sorted(recipient_ids):
        recipient_key = f"{event_key}:{account_id}"
        exists = db.scalar(
            select(StaffNotification.id).where(StaffNotification.event_key == recipient_key)
        )
        if exists is not None:
            continue
        db.add(StaffNotification(
            account_id=account_id,
            organization_id=organization_id,
            property_listing_id=property_listing_id,
            category=category,
            title=title,
            message=message,
            target_url=target_url,
            event_key=recipient_key,
        ))
        created += 1
    return created


def notify_staff_admins(
    db: Session,
    *,
    category: str,
    title: str,
    message: str,
    target_url: str | None,
    event_key: str,
    property_listing_id: int | None = None,
    organization_id: int | None = None,
) -> int:
    admin_ids = set(db.scalars(
        select(UserAccount.id).where(
            UserAccount.is_active.is_(True),
            func.lower(UserAccount.role).in_(["admin", "administrator", "platform_admin"]),
        )
    ).all())
    return _insert_for_recipients(
        db, admin_ids, category=category, title=title, message=message,
        target_url=target_url, event_key=event_key,
        property_listing_id=property_listing_id, organization_id=organization_id,
    )


def notify_staff_for_property(
    db: Session,
    property_listing_id: int,
    *,
    category: str,
    title: str,
    message: str,
    target_url: str | None,
    event_key: str,
) -> int:
    listing = db.get(PropertyListing, property_listing_id)
    if listing is None:
        return notify_staff_admins(
            db, category=category, title=title, message=message,
            target_url=target_url, event_key=event_key,
            property_listing_id=property_listing_id,
        )

    recipient_ids = set(db.scalars(
        select(UserAccount.id).where(
            UserAccount.is_active.is_(True),
            func.lower(UserAccount.role).in_(["admin", "administrator", "platform_admin"]),
        )
    ).all())

    if listing.developer_organization_id is not None:
        developer_ids = db.scalars(
            select(UserAccount.id)
            .join(DeveloperOrganizationMembership, DeveloperOrganizationMembership.account_id == UserAccount.id)
            .where(
                DeveloperOrganizationMembership.organization_id == listing.developer_organization_id,
                DeveloperOrganizationMembership.status == "active",
                UserAccount.is_active.is_(True),
                func.lower(UserAccount.role) == "developer",
            )
        ).all()
        recipient_ids.update(developer_ids)

    partner_ids = db.scalars(
        select(UserAccount.id)
        .join(PropertyChannelPartnerAssignment, PropertyChannelPartnerAssignment.channel_partner_account_id == UserAccount.id)
        .where(
            PropertyChannelPartnerAssignment.property_listing_id == listing.id,
            PropertyChannelPartnerAssignment.ended_at.is_(None),
            UserAccount.is_active.is_(True),
            func.lower(UserAccount.role) == "channel partner",
        )
    ).all()
    recipient_ids.update(partner_ids)

    return _insert_for_recipients(
        db, recipient_ids, category=category, title=title, message=message,
        target_url=target_url, event_key=event_key,
        property_listing_id=listing.id, organization_id=listing.developer_organization_id,
    )


def _notification_data(item: StaffNotification) -> dict:
    return {
        "id": item.id, "category": item.category, "title": item.title,
        "message": item.message, "target_url": item.target_url,
        "property_listing_id": item.property_listing_id,
        "organization_id": item.organization_id, "is_read": item.is_read,
        "read_at": item.read_at, "created_at": item.created_at,
    }


@router.get("")
def list_staff_notifications(
    request: Request,
    unread_only: bool = False,
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    account = _staff_account(request, db)
    statement = select(StaffNotification).where(StaffNotification.account_id == account.id)
    if unread_only:
        statement = statement.where(StaffNotification.is_read.is_(False))
    rows = db.scalars(statement.order_by(
        StaffNotification.created_at.desc(), StaffNotification.id.desc()
    ).limit(limit)).all()
    return [_notification_data(item) for item in rows]


@router.get("/unread-count")
def staff_notification_unread_count(request: Request, db: Session = Depends(get_db)):
    account = _staff_account(request, db)
    count = db.scalar(select(func.count(StaffNotification.id)).where(
        StaffNotification.account_id == account.id,
        StaffNotification.is_read.is_(False),
    ))
    return {"unread_count": int(count or 0)}


@router.patch("/read-all")
def mark_all_staff_notifications_read(request: Request, db: Session = Depends(get_db)):
    account = _staff_account(request, db)
    result = db.execute(
        update(StaffNotification)
        .where(StaffNotification.account_id == account.id, StaffNotification.is_read.is_(False))
        .values(is_read=True, read_at=datetime.utcnow())
    )
    db.commit()
    return {"updated": int(result.rowcount or 0)}


@router.patch("/{notification_id}/read")
def mark_staff_notification_read(
    notification_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    account = _staff_account(request, db)
    item = db.scalar(select(StaffNotification).where(
        StaffNotification.id == notification_id,
        StaffNotification.account_id == account.id,
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Notification not found.")
    if not item.is_read:
        item.is_read = True
        item.read_at = datetime.utcnow()
        db.commit()
        db.refresh(item)
    return _notification_data(item)
