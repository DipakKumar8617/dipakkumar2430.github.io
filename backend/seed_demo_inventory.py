import sys
sys.path.insert(0, "backend")

from sqlalchemy import select
from app.config import APP_ENV
from app.database import DATABASE_URL, SessionLocal
from app.models import PropertyListing

if APP_ENV != "development":
    raise SystemExit("STOP: Demo seeding is allowed only in development.")

if DATABASE_URL.database != "realiq" or DATABASE_URL.host not in ("127.0.0.1", "localhost"):
    raise SystemExit("STOP: Database is not the expected local RealIQ database.")

properties = [
    ("DEMO • Meridian Heights", "apartment", "New Town", 19200000, 3, 1420, "Contemporary 3 BHK sample apartment in New Town. DEMO LISTING — not a verified property offer.", "photo-1600607687939-ce8a6c25118c"),
    ("DEMO • Orchid Residences", "apartment", "Rajarhat", 34000000, 4, 2180, "Spacious 4 BHK sample residence in Rajarhat. DEMO LISTING — not a verified property offer.", "photo-1600599761598-3b6c9e8c7f7a"),
    ("DEMO • Birchwood Court", "apartment", "EM Bypass", 9400000, 2, 980, "Practical 2 BHK sample home near EM Bypass. DEMO LISTING — not a verified property offer.", "photo-1600607687920-4e2a09cf159d"),
    ("DEMO • The Royal Courtyard", "villa", "Alipore", 52500000, 4, 3100, "Luxury-style sample villa in Alipore. DEMO LISTING — not a verified property offer.", "photo-1600585154340-be6161a56a0c"),
    ("DEMO • Lakeview Terraces", "apartment", "Ballygunge", 21800000, 3, 1650, "Premium sample 3 BHK near Ballygunge. DEMO LISTING — not a verified property offer.", "photo-1600566753086-00f18fb6b3ea"),
    ("DEMO • Urban Nest", "apartment", "Salt Lake", 7800000, 2, 1050, "Modern sample 2 BHK in Salt Lake. DEMO LISTING — not a verified property offer.", "photo-1600047509807-ba8f99d2cdde"),
    ("DEMO • Skyline One", "apartment", "New Town", 15600000, 3, 1325, "High-rise sample 3 BHK in New Town. DEMO LISTING — not a verified property offer.", "photo-1600607687644-c7171b42498f"),
    ("DEMO • Greenfield Villas", "villa", "Rajarhat", 28500000, 4, 2600, "Family-sized sample villa in Rajarhat. DEMO LISTING — not a verified property offer.", "photo-1600566753190-17f0baa2a6c3"),
    ("DEMO • Parkside Living", "apartment", "Tollygunge", 11200000, 3, 1250, "Well-planned sample 3 BHK in Tollygunge. DEMO LISTING — not a verified property offer.", "photo-1600607688969-a5bfcd646154"),
    ("DEMO • The Address", "apartment", "Behala", 6200000, 2, 890, "Affordable sample 2 BHK in Behala. DEMO LISTING — not a verified property offer.", "photo-1600607687939-ce8a6c25118c"),
]

with SessionLocal() as db:
    existing = set(db.scalars(
        select(PropertyListing.title).where(
            PropertyListing.title.like("DEMO • %")
        )
    ).all())

    added = 0
    for title, kind, area, price, beds, sqft, description, photo in properties:
        if title in existing:
            continue

        db.add(PropertyListing(
            developer_organization_id=None,
            title=title,
            property_type=kind,
            city="Kolkata",
            state="West Bengal",
            price_inr=price,
            bedrooms=beds,
            area_sqft=sqft,
            description=description,
            image_url=f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1200&q=85",
            availability_status="available",
            inventory_mode="single",
            is_published=True,
        ))
        added += 1

    db.commit()
    print(f"Added {added} demo listings.")
    print(f"Total demo listings: {len(existing) + added}")
