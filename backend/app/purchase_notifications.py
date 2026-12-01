"""Transactional buyer notifications for purchase lifecycle events."""

from sqlalchemy import select

from .models import BuyerNotification, PropertyListing, RealEstateTransaction


def notify_buyer_purchase(
    db, *, transaction_id, category, title, message, event_key
):
    """Add one idempotent notification in the caller's transaction."""
    transaction = db.get(RealEstateTransaction, transaction_id)
    if transaction is None or transaction.buyer_account_id is None:
        return

    existing = db.scalar(
        select(BuyerNotification.id).where(
            BuyerNotification.event_key == event_key
        )
    )
    if existing is not None:
        return

    listing = db.get(PropertyListing, transaction.property_listing_id)
    property_title = (
        listing.title if listing else f"property #{transaction.property_listing_id}"
    )
    db.add(
        BuyerNotification(
            account_id=transaction.buyer_account_id,
            category=category,
            title=title,
            message=message.format(property_title=property_title),
            target_url="/buyer/journey",
            event_key=event_key,
        )
    )
