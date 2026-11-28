from backend.app.buyer import PropertyListingData


def test_property_listing_schema_exposes_optional_details():
    payload = PropertyListingData(
        id=1, title="Example", property_type="apartment", city="Kolkata",
        state="West Bengal", price_inr=10000000, bedrooms=2, area_sqft=900,
        description=None, image_url=None, availability_status="available",
        bathrooms=2, balconies=1, carpet_area_sqft=760,
        furnishing_status="semi-furnished", amenities=["Lift"],
        nearby_landmarks=["Metro station"], gallery_images=[]
    )
    data = payload.model_dump()
    assert data["bathrooms"] == 2
    assert data["amenities"] == ["Lift"]
    assert data["nearby_landmarks"] == ["Metro station"]


def test_property_listing_schema_allows_unsupplied_details():
    payload = PropertyListingData(
        id=2, title="Example", property_type="plot", city="Kolkata",
        state="West Bengal", price_inr=None, bedrooms=None, area_sqft=None,
        description=None, image_url=None, availability_status="available"
    )
    assert payload.bathrooms is None
    assert payload.amenities is None
