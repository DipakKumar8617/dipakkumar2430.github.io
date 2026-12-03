from tests.test_buyer_profile import login_with_otp
from backend.app.database import SessionLocal
from backend.app.models import BuyerEnquiry, PropertyInventoryItem, PropertyListing


def test_buyer_pages_redirect_unauthenticated_users(client):
    for path in ("/buyer", "/buyer/onboarding", "/buyer/dashboard"):
        response = client.get(path, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/buyer/login"


def test_new_buyer_is_sent_to_onboarding(client):
    login_with_otp(client, "+919876543221")

    response = client.get("/buyer", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/buyer/onboarding"

    response = client.get("/buyer/onboarding")
    assert response.status_code == 200
    assert "Indian Resident" in response.text
    assert "NRI / Overseas" in response.text

    response = client.get("/buyer/dashboard", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/buyer/onboarding"


def test_profiled_buyer_can_open_buyer_dashboard(client):
    login_with_otp(client, "+919876543222")

    save_response = client.put(
        "/api/buyer/profile",
        json={
            "buyer_type": "indian_resident",
            "full_name": "Buyer Page Test",
            "preferred_city": "Kolkata",
        },
    )
    assert save_response.status_code == 200

    response = client.get("/buyer", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/buyer/dashboard"

    response = client.get("/buyer/dashboard")
    assert response.status_code == 200
    assert "Buyer OS" in response.text
    assert "buyerName" in response.text
    assert "Next phase" in response.text


def test_buyer_cannot_open_staff_dashboard(client):
    login_with_otp(client, "+919876543223")

    response = client.get("/dashboard", follow_redirects=False)
    assert response.status_code == 403

def test_login_page_preserves_destination_without_buyer_role_option(client):
    response = client.get("/buyer/login")
    assert response.status_code == 200
    assert "Sign in to your account" in response.text
    assert 'id="loginForm"' not in response.text

    login_response = client.get("/login.html?next=/buyer")
    assert login_response.status_code == 200
    assert "const initialRole = 'Developer';" in login_response.text
    assert "property_id" in login_response.text
    assert "function getPostLoginRedirect" in login_response.text

    otp_response = client.get("/otp-login.html?next=/buyer")
    assert otp_response.status_code == 200
    assert "function getPostLoginRedirect" in otp_response.text
    assert "getPostLoginRedirect(data.redirect || '/dashboard')" in otp_response.text

def test_buyer_enquiry_is_saved_before_registration(client):
    response = client.post(
        "/api/buyer/enquiries",
        json={
            "full_name": "  Rounit Kumar  ",
            "email": " Rounit@example.com ",
            "phone": "+91 98765 43210",
            "city": " Kolkata ",
            "state": " West Bengal ",
        },
    )

    assert response.status_code == 201
    result = response.json()
    assert result["success"] is True
    assert result["redirect"] == "/inventory"
    assert isinstance(result["enquiry_id"], int)

    with SessionLocal() as db:
        enquiry = db.get(BuyerEnquiry, result["enquiry_id"])
        assert enquiry is not None
        assert enquiry.full_name == "Rounit Kumar"
        assert enquiry.email == "rounit@example.com"
        assert enquiry.phone == "+91 98765 43210"
        assert enquiry.city == "Kolkata"
        assert enquiry.state == "West Bengal"
        assert enquiry.status == "new"


def test_buyer_enquiry_rejects_invalid_email(client):
    response = client.post(
        "/api/buyer/enquiries",
        json={
            "full_name": "Test Buyer",
            "email": "not-an-email",
            "phone": "+91 98765 43210",
            "city": "Kolkata",
            "state": "West Bengal",
        },
    )
    assert response.status_code == 422

def test_inventory_page_shows_database_backed_empty_state(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    assert "/api/buyer/inventory" in response.text
    assert "No published properties are currently available." in response.text

    api_response = client.get("/api/buyer/inventory")
    assert api_response.status_code == 200
    assert api_response.json() == []


def test_inventory_only_returns_published_available_listings(client):
    with SessionLocal() as db:
        published = PropertyListing(
            title="Published Test Apartment",
            property_type="apartment",
            city="Kolkata",
            state="West Bengal",
            price_inr=12500000,
            bedrooms=3,
            area_sqft=1420,
            description="Test fixture listing, not production inventory.",
            availability_status="available",
            is_published=True,
        )
        draft = PropertyListing(
            title="Unpublished Draft",
            property_type="villa",
            city="Kolkata",
            state="West Bengal",
            availability_status="available",
            is_published=False,
        )
        sold = PropertyListing(
            title="Already Sold Property",
            property_type="plot",
            city="Kolkata",
            state="West Bengal",
            availability_status="sold",
            is_published=True,
        )
        db.add_all([published, draft, sold])
        db.commit()
        published_id = published.id

    response = client.get("/api/buyer/inventory")
    assert response.status_code == 200
    result = response.json()

    assert len(result) == 1
    assert result[0]["id"] == published_id
    assert result[0]["title"] == "Published Test Apartment"
    assert result[0]["price_inr"] == 12500000
    assert result[0]["availability_status"] == "available"

def test_selected_property_is_preserved_through_buyer_login(client):
    response = client.get("/buyer?property_id=42", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == (
        "/buyer/login?property_id=42&next=%2Fproperty%2F42"
    )

    invalid = client.get("/buyer?property_id=../bad", follow_redirects=False)
    assert invalid.status_code == 303
    assert invalid.headers["location"] == "/buyer/login"


def test_selected_property_survives_new_buyer_onboarding_redirect(client):
    login_with_otp(client, "+919876540999")

    response = client.get("/buyer?property_id=42", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/buyer/onboarding?property_id=42"

    onboarding = client.get(response.headers["location"])
    assert onboarding.status_code == 200
    assert 'id="selectedPropertyContext"' in onboarding.text
    assert "loadSelectedPropertyContext" in onboarding.text
    assert "selectedPropertyId" in onboarding.text


def test_direct_purchase_resume_accepts_post_approval_states():
    from pathlib import Path

    source = Path("buyer-purchase.html").read_text(encoding="utf-8")
    assert (
        "['terms_agreed', 'booking_pending', 'booked', 'completed'].includes(status)"
        in source
    )


def test_buyer_dashboard_expired_session_uses_buyer_login():
    from pathlib import Path

    source = Path("buyer-dashboard.html").read_text(encoding="utf-8")
    assert "window.location.replace('/buyer/login?next='" in source
    assert "window.location.replace('/index.html#login')" not in source
    assert "window.location.pathname + window.location.search" in source


def test_direct_purchase_resume_recovers_server_inventory_assignment():
    from pathlib import Path

    html = (Path(__file__).resolve().parents[1] / "buyer-purchase.html").read_text(
        encoding="utf-8"
    )
    start = html.index("async function completeDirectBooking(transactionId)")
    end = html.index("// Investor demo state", start)
    function = html[start:end]

    wait_index = function.index("await waitForDeveloperDecision(transactionId)")
    fetch_index = function.index(
        "const transaction = await api(`/api/transactions/${transactionId}`)"
    )
    assignment_index = function.index(
        "const serverInventoryItemId = transaction.inventory_item_id"
    )
    selection_index = function.index(
        "if (purchaseState.inventoryItemId == null)"
    )

    assert wait_index < fetch_index < assignment_index < selection_index
    assert "savePurchaseState({inventoryItemId: assignedInventoryItemId})" in function
    assert "The server returned an invalid inventory assignment." in function


def test_direct_purchase_resume_recovers_server_hold_and_booking():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    page = (root / "buyer-purchase.html").read_text(encoding="utf-8")
    api = (root / "backend/app/transactions.py").read_text(encoding="utf-8")

    assert '"recoverable_hold"' in api
    assert '"recoverable_booking"' in api
    assert "booking.inventory_hold_id" in api
    assert "InventoryHold.expires_at > now" in api

    start = page.index("async function completeDirectBooking(transactionId)")
    end = page.index("// Investor demo state", start)
    function = page[start:end]

    assert "transaction.recoverable_hold" in function
    assert "transaction.recoverable_booking" in function
    assert "holdId:" in function
    assert "bookingId:" in function
    assert function.index("transaction.recoverable_hold") < function.index(
        "await post(`/api/transactions/${transactionId}/hold`)"
    )
    assert function.index("transaction.recoverable_booking") < function.index(
        "await post(`/api/transactions/${transactionId}/booking`"
    )


def test_payment_retry_reuses_failed_attempt_but_blocks_expired_booking_checkout():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    page = (root / "buyer-purchase.html").read_text(encoding="utf-8")

    start = page.index("async function startPayment(booking)")
    end = page.index("async function completeNegotiatedBooking", start)
    function = page[start:end]

    assert "['cancelled', 'refunded']" in function
    assert "booking.expires_at" in function
    assert "Date.now() >= bookingExpiry" in function
    assert "await loadRazorpay();" in function
    assert "['failed', 'cancelled', 'refunded']" not in function
    assert "realiq-booking-${booking.id}" in function


def test_buyer_journey_endpoint_has_booking_and_payment_models(client):
    from backend.app import buyer as buyer_routes
    from backend.app.models import Booking, PaymentAttempt

    assert buyer_routes.Booking is Booking
    assert buyer_routes.PaymentAttempt is PaymentAttempt

    login_with_otp(client, "+919876543220")
    response = client.get("/api/buyer/journey")

    assert response.status_code == 200
    assert response.json() == []


def test_buyer_journey_summary_never_uses_an_older_booking_or_payment():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "buyer-journey.html").read_text(
        encoding="utf-8"
    )
    assert "const booking=latest?.booking||null;" in source
    assert "const payment=latest?.payment||null;" in source
    assert "journeys.find(x=>x.payment)" not in source
    assert "bookings[0]" not in source


def test_buyer_journey_exposes_only_safe_transaction_event_fields():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "backend/app/buyer.py").read_text(
        encoding="utf-8"
    )
    start = source.find("events = db.scalars(")
    assert start >= 0, "Journey transaction-event query not found."
    journey = source[start:start + 2200]
    assert '"event_type": event.event_type' in journey
    assert '"from_status": event.from_status' in journey
    assert '"to_status": event.to_status' in journey
    assert '"created_at": event.created_at' in journey
    assert '"details": event.details' not in journey
from pathlib import Path


def test_negotiated_purchase_checks_approval_and_recovers_server_state():
    page = (Path(__file__).resolve().parents[1] / "buyer-purchase.html").read_text(
        encoding="utf-8"
    )
    start = page.index("async function completeNegotiatedBooking(transactionId)")
    end = page.index("async function completeDirectBooking(transactionId)", start)
    function = page[start:end]

    approval_check = function.index("transactionStatus")
    assignment = function.index("/inventory`")
    assert approval_check < assignment
    assert "transaction.recoverable_hold" in function
    assert "transaction.recoverable_booking" in function
    assert "transaction.inventory_item_id" in function
    assert "No inventory assignment or payment was initiated." in function

def test_profiled_buyer_returns_to_property_but_resumes_site_visit_in_dashboard(client):
    login_with_otp(client, "+919876543220")

    saved = client.put(
        "/api/buyer/profile",
        json={
            "buyer_type": "indian_resident",
            "full_name": "Returning Buyer",
            "preferred_city": "Kolkata",
        },
    )
    assert saved.status_code == 200

    property_response = client.get("/buyer?property_id=42", follow_redirects=False)
    assert property_response.status_code == 303
    assert property_response.headers["location"] == "/property/42"

    visit_response = client.get(
        "/buyer?property_id=42&resume=site_visit",
        follow_redirects=False,
    )
    assert visit_response.status_code == 303
    assert visit_response.headers["location"] == (
        "/buyer/dashboard?property_id=42&resume=site_visit"
    )


def test_buyer_unit_search_filters_available_published_inventory_and_paginates(client):
    with SessionLocal() as db:
        project = PropertyListing(
            title="Lakeview Residences",
            project_name="Lakeview Residences",
            property_type="apartment",
            city="Kolkata",
            state="West Bengal",
            price_inr=12000000,
            bedrooms=2,
            area_sqft=1100,
            description="Published project fixture.",
            availability_status="available",
            is_published=True,
        )
        draft = PropertyListing(
            title="Private Draft Project",
            project_name="Private Draft Project",
            property_type="apartment",
            city="Kolkata",
            state="West Bengal",
            availability_status="available",
            is_published=False,
        )
        sold_project = PropertyListing(
            title="Sold Project",
            project_name="Sold Project",
            property_type="apartment",
            city="Kolkata",
            state="West Bengal",
            availability_status="sold",
            is_published=True,
        )
        db.add_all([project, draft, sold_project])
        db.flush()

        db.add_all([
            PropertyInventoryItem(
                property_listing_id=project.id,
                item_type="unit",
                unit_code="A-101",
                price_inr=12000000,
                bedrooms=2,
                area_sqft=1100,
                availability_status="available",
            ),
            PropertyInventoryItem(
                property_listing_id=project.id,
                item_type="unit",
                unit_code="A-102",
                price_inr=14500000,
                bedrooms=3,
                area_sqft=1400,
                availability_status="available",
            ),
            PropertyInventoryItem(
                property_listing_id=project.id,
                item_type="unit",
                unit_code="A-103",
                price_inr=13000000,
                bedrooms=2,
                area_sqft=1200,
                availability_status="reserved",
            ),
            PropertyInventoryItem(
                property_listing_id=draft.id,
                item_type="unit",
                unit_code="D-101",
                price_inr=9000000,
                bedrooms=2,
                area_sqft=1000,
                availability_status="available",
            ),
            PropertyInventoryItem(
                property_listing_id=sold_project.id,
                item_type="unit",
                unit_code="S-101",
                price_inr=9000000,
                bedrooms=2,
                area_sqft=1000,
                availability_status="available",
            ),
        ])
        db.commit()

    response = client.get(
        "/api/buyer/inventory/units/search",
        params={
            "q": "Lakeview",
            "city": "Kolkata",
            "min_price": 10000000,
            "max_price": 15000000,
            "min_bedrooms": 2,
            "max_bedrooms": 3,
            "min_area": 1000,
            "max_area": 1500,
            "page": 1,
            "page_size": 1,
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert result["total"] == 2
    assert result["page"] == 1
    assert result["page_size"] == 1
    assert result["total_pages"] == 2
    assert len(result["items"]) == 1
    assert result["items"][0]["project_name"] == "Lakeview Residences"
    assert result["items"][0]["unit_code"] in {"A-101", "A-102"}
    assert result["items"][0]["availability_status"] == "available"

    second_page = client.get(
        "/api/buyer/inventory/units/search",
        params={"q": "Lakeview", "page": 2, "page_size": 1},
    )
    assert second_page.status_code == 200
    assert second_page.json()["total"] == 2
    assert second_page.json()["items"][0]["unit_code"] != result["items"][0]["unit_code"]
