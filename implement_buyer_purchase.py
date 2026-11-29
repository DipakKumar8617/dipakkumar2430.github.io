from pathlib import Path

buyer = Path("backend/app/buyer.py")
source = buyer.read_text(encoding="utf-8")

if "PropertyInventoryItem," not in source:
    source = source.replace(
        "    PropertyListing,\n",
        "    PropertyListing,\n    PropertyInventoryItem,\n",
        1
    )

anchor = "    return listing\n# --------------------------------------------------\n# BUYER PROPERTY SHORTLIST"
endpoint = '''
    return listing


@router.get("/inventory/{listing_id}/items")
def get_public_property_inventory_items(
    listing_id: int,
    db: Session = Depends(get_db),
):
    """Return purchasable units for a published, available property."""
    listing = db.scalar(
        select(PropertyListing).where(
            PropertyListing.id == listing_id,
            PropertyListing.is_published.is_(True),
            PropertyListing.availability_status == "available",
        )
    )
    if listing is None:
        raise HTTPException(status_code=404, detail="Property not found.")

    items = db.scalars(
        select(PropertyInventoryItem)
        .where(
            PropertyInventoryItem.property_listing_id == listing_id,
            PropertyInventoryItem.availability_status == "available",
        )
        .order_by(PropertyInventoryItem.id.asc())
    ).all()

    return [
        {
            "id": item.id,
            "item_type": item.item_type,
            "unit_code": item.unit_code,
            "price_inr": item.price_inr,
            "bedrooms": item.bedrooms,
            "area_sqft": item.area_sqft,
            "availability_status": item.availability_status,
        }
        for item in items
    ]


# --------------------------------------------------
# BUYER PROPERTY SHORTLIST'''
if anchor not in source:
    raise SystemExit("Could not find buyer.py insertion point. No files changed.")

source = source.replace(anchor, endpoint, 1)
buyer.write_text(source, encoding="utf-8")

page = r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#f7f6f1">
  <title>Continue Purchase | RealIQ</title>
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/realiq-luxury-theme.css">
  <style>
    body { background:#f7f6f1; color:#242820; }
    .purchase-shell { max-width:1080px; margin:0 auto; padding:42px 22px 72px; }
    .purchase-top { display:flex; justify-content:space-between; align-items:center; gap:16px; margin-bottom:34px; }
    .purchase-brand { color:#304638; font-weight:800; letter-spacing:.08em; }
    .purchase-back { color:#526957; text-decoration:none; font-weight:650; }
    .purchase-heading { margin-bottom:28px; }
    .purchase-eyebrow { color:#ad8950; font-size:12px; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
    .purchase-heading h1 { color:#304638; font-size:clamp(30px,5vw,44px); margin:9px 0; }
    .purchase-heading p { color:#77796f; margin:0; }
    .purchase-grid { display:grid; grid-template-columns:minmax(0,1.3fr) minmax(280px,.7fr); gap:22px; align-items:start; }
    .purchase-panel { background:#fffefa; border:1px solid rgba(45,48,40,.13); border-radius:18px; padding:26px; box-shadow:0 12px 34px rgba(36,53,43,.06); }
    .purchase-panel h2 { color:#304638; font-size:20px; margin:0 0 8px; }
    .muted { color:#77796f; }
    .unit-list { display:grid; gap:10px; margin-top:18px; }
    .unit-option { display:flex; align-items:center; gap:12px; padding:15px; border:1px solid rgba(45,48,40,.16); border-radius:12px; cursor:pointer; }
    .unit-option:has(input:checked) { border-color:#ad8950; background:#faf7ef; }
    .unit-option input { accent-color:#405c48; }
    .unit-info { flex:1; }
    .unit-name { color:#304638; font-weight:750; }
    .unit-meta { color:#77796f; font-size:13px; margin-top:4px; }
    .unit-price { color:#304638; font-weight:800; white-space:nowrap; }
    .choice-list { display:grid; gap:12px; margin-top:18px; }
    .choice { display:block; border:1px solid rgba(45,48,40,.16); border-radius:13px; padding:17px; cursor:pointer; }
    .choice:has(input:checked) { border-color:#ad8950; background:#faf7ef; }
    .choice input { accent-color:#405c48; margin-right:9px; }
    .choice strong { color:#304638; }
    .choice small { display:block; color:#77796f; margin:8px 0 0 25px; line-height:1.5; }
    .purchase-submit { width:100%; margin-top:22px; border:0; border-radius:10px; padding:15px 18px; background:#304638; color:#fffefa; font-weight:750; cursor:pointer; }
    .purchase-submit:disabled { opacity:.55; cursor:not-allowed; }
    .property-summary { background:#304638; color:#fffefa; }
    .property-summary h2 { color:#fffefa; }
    .summary-label { color:#c5a875; font-size:11px; text-transform:uppercase; letter-spacing:.13em; font-weight:800; }
    .summary-title { font-size:21px; font-weight:750; margin:10px 0; }
    .summary-location { color:#e0e3dc; line-height:1.6; }
    .summary-price { border-top:1px solid rgba(255,255,255,.2); margin-top:20px; padding-top:18px; }
    .summary-price strong { display:block; font-size:22px; margin-top:5px; }
    .status-message { margin-top:14px; font-size:14px; color:#526957; min-height:20px; }
    @media(max-width:760px) { .purchase-grid { grid-template-columns:1fr; } .purchase-shell { padding:25px 15px 50px; } .purchase-panel { padding:20px; } }
  </style>
</head>
<body>
  <main class="purchase-shell">
    <div class="purchase-top">
      <div class="purchase-brand">RealIQ</div>
      <a class="purchase-back" id="backLink" href="/inventory">← Back to property</a>
    </div>

    <header class="purchase-heading">
      <div class="purchase-eyebrow">Your property journey · Next step</div>
      <h1>Continue with this property</h1>
      <p>Choose the unit and how you would like to proceed with the developer.</p>
    </header>

    <div class="purchase-grid">
      <section class="purchase-panel">
        <h2>01. Select your unit</h2>
        <p class="muted">Only currently available units are shown.</p>
        <div id="unitList" class="unit-list"><p class="muted">Loading available units…</p></div>

        <div style="height:1px;background:rgba(45,48,40,.12);margin:25px 0"></div>

        <h2>02. Choose how to proceed</h2>
        <div class="choice-list">
          <label class="choice">
            <input type="radio" name="transactionType" value="direct_booking" checked>
            <strong>Direct Booking</strong>
            <small>Proceed with the selected unit at its listed terms and continue through the booking process.</small>
          </label>
          <label class="choice">
            <input type="radio" name="transactionType" value="negotiation">
            <strong>Negotiate with Developer</strong>
            <small>Start a property-specific negotiation with the developer before moving towards booking.</small>
          </label>
        </div>

        <button class="purchase-submit" id="continuePurchase" disabled>Continue</button>
        <div class="status-message" id="statusMessage" role="status"></div>
      </section>

      <aside class="purchase-panel property-summary">
        <div class="summary-label">Selected property</div>
        <div class="summary-title" id="propertyTitle">Loading property…</div>
        <div class="summary-location" id="propertyLocation"></div>
        <div class="summary-price">
          <div class="summary-label">Listed property price</div>
          <strong id="propertyPrice">—</strong>
        </div>
      </aside>
    </div>
  </main>

  <script>
    (() => {
      const params = new URLSearchParams(window.location.search);
      const propertyId = Number(params.get('property_id'));
      const unitList = document.getElementById('unitList');
      const submit = document.getElementById('continuePurchase');
      const status = document.getElementById('statusMessage');
      const money = value => value == null ? 'Price on request' :
        new Intl.NumberFormat('en-IN', { style:'currency', currency:'INR', maximumFractionDigits:0 }).format(value);

      if (!Number.isInteger(propertyId) || propertyId < 1) {
        unitList.textContent = 'Invalid property. Please return to inventory.';
        return;
      }

      document.getElementById('backLink').href = `/property/${propertyId}`;

      let selectedProperty = null;
      let availableUnits = [];

      function renderUnits() {
        if (!availableUnits.length) {
          unitList.textContent = 'No purchasable units are currently available for this property. Please contact the developer.';
          return;
        }
        unitList.innerHTML = availableUnits.map((unit, index) => {
          const name = unit.item_type === 'single' ? 'Entire property' : `Unit ${unit.unit_code || unit.id}`;
          const details = [
            unit.bedrooms == null ? null : `${unit.bedrooms} bedrooms`,
            unit.area_sqft == null ? null : `${unit.area_sqft.toLocaleString('en-IN')} sq.ft.`
          ].filter(Boolean).join(' · ');
          return `<label class="unit-option">
            <input type="radio" name="inventoryItem" value="${unit.id}" ${index === 0 ? 'checked' : ''}>
            <span class="unit-info"><span class="unit-name">${name}</span><span class="unit-meta">${details || 'Available unit'}</span></span>
            <span class="unit-price">${money(unit.price_inr)}</span>
          </label>`;
        }).join('');
        submit.disabled = false;
      }

      async function load() {
        try {
          const [propertyResponse, unitsResponse] = await Promise.all([
            fetch(`/api/buyer/inventory/${propertyId}`, { headers:{ Accept:'application/json' } }),
            fetch(`/api/buyer/inventory/${propertyId}/items`, { headers:{ Accept:'application/json' } })
          ]);
          if (!propertyResponse.ok || !unitsResponse.ok) throw new Error('This property is unavailable or could not be loaded.');
          selectedProperty = await propertyResponse.json();
          availableUnits = await unitsResponse.json();

          document.getElementById('propertyTitle').textContent = selectedProperty.title || 'Selected property';
          document.getElementById('propertyLocation').textContent =
            [selectedProperty.locality, selectedProperty.city, selectedProperty.state].filter(Boolean).join(', ');
          document.getElementById('propertyPrice').textContent = money(selectedProperty.price_inr);
          renderUnits();
        } catch (error) {
          unitList.textContent = error.message || 'Could not load property details.';
        }
      }

      submit.addEventListener('click', async () => {
        const selectedUnit = document.querySelector('input[name="inventoryItem"]:checked');
        const transactionType = document.querySelector('input[name="transactionType"]:checked')?.value;
        if (!selectedUnit || !transactionType) {
          status.textContent = 'Select an available unit and a purchase option.';
          return;
        }

        submit.disabled = true;
        status.textContent = 'Creating your property transaction…';

        try {
          const response = await fetch('/api/transactions', {
            method:'POST',
            headers:{ 'Content-Type':'application/json', Accept:'application/json' },
            body:JSON.stringify({
              property_listing_id: propertyId,
              inventory_item_id: Number(selectedUnit.value),
              transaction_type: transactionType
            })
          });

          if (response.status === 401 || response.status === 403) {
            const next = `/buyer-purchase.html?property_id=${propertyId}`;
            window.location.assign(`/buyer/login?property_id=${propertyId}&next=${encodeURIComponent(next)}`);
            return;
          }

          const result = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(result.detail || 'The transaction could not be created. Please refresh and try again.');

          const transactionId = result.id ?? result.transaction_id;
          if (!transactionId) throw new Error('Transaction created, but the response did not include its ID. Please contact support before retrying.');

          status.textContent = transactionType === 'direct_booking'
            ? 'Your direct-booking transaction has been created. The next booking step can now be completed.'
            : 'Your negotiation transaction has been created. You can now proceed with the developer negotiation.';

          submit.textContent = 'Transaction created';
        } catch (error) {
          status.textContent = error.message || 'Something went wrong.';
          submit.disabled = false;
        }
      });

      load();
    })();
  </script>
</body>
</html>
'''

Path("buyer-purchase.html").write_text(page, encoding="utf-8")

detail = Path("property-detail.html")
html = detail.read_text(encoding="utf-8")
old = '''      continueButton.addEventListener('click', () => {
        const params = new URLSearchParams({
          property_id: String(property.id)
        });

        window.location.assign(`/buyer/dashboard?${params.toString()}`);
      });'''
new = '''      continueButton.addEventListener('click', () => {
        const params = new URLSearchParams({
          property_id: String(property.id)
        });

        window.location.assign(`/buyer-purchase.html?${params.toString()}`);
      });'''
if old not in html:
    raise SystemExit("Could not find Continue button handler. Backend and purchase page were written; property-detail.html was not changed.")
html = html.replace(old, new, 1)
detail.write_text(html, encoding="utf-8")

print("Purchase flow files updated.")
