from pathlib import Path

page = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f7f6f1">
<title>Your Purchase Journey | RealIQ</title>
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/realiq-luxury-theme.css">
<style>
:root {
  --olive:#304638; --olive2:#405c48; --gold:#ad8950;
  --gold-light:#c5a875; --paper:#f7f6f1; --white:#fffefa;
  --ink:#242820; --muted:#77796f; --line:rgba(45,48,40,.13);
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:inherit}
.purchase-shell{max-width:1240px;margin:auto;padding:28px 24px 80px}
.topbar{display:flex;align-items:center;justify-content:space-between;margin-bottom:35px}
.brand{font-size:23px;font-weight:850;letter-spacing:.08em;color:var(--olive)}
.back-link{color:var(--olive2);text-decoration:none;font-weight:700}
.eyebrow{color:var(--gold);font-size:11px;font-weight:850;letter-spacing:.17em;text-transform:uppercase}
.heading{margin-bottom:25px}
.heading h1{font-size:clamp(30px,4vw,43px);color:var(--olive);margin:9px 0}
.heading p{color:var(--muted);margin:0}
.hero{display:grid;grid-template-columns:1.35fr .65fr;gap:22px;margin-bottom:25px}
.photo-wrap{height:390px;position:relative;overflow:hidden;border-radius:20px;background:linear-gradient(135deg,#354d3d,#9b987e)}
.photo-wrap img{width:100%;height:100%;object-fit:cover;display:none}
.photo-overlay{position:absolute;inset:auto 0 0;padding:55px 25px 24px;background:linear-gradient(transparent,rgba(20,32,24,.78));color:white}
.photo-overlay h2{font-size:27px;margin:8px 0 5px}
.photo-overlay p{margin:0;color:#f1eee5}
.photo-tag{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.3);padding:7px 11px;border-radius:30px;font-size:11px;letter-spacing:.08em;text-transform:uppercase}
.hero-side{background:var(--olive);color:white;border-radius:20px;padding:26px;display:flex;flex-direction:column;justify-content:space-between}
.hero-side h3{font-size:21px;margin:10px 0}
.hero-side p{color:#e1e5dd;line-height:1.7;font-size:14px}
.hero-price{border-top:1px solid rgba(255,255,255,.2);padding-top:20px;margin-top:25px}
.hero-price small{color:var(--gold-light);text-transform:uppercase;letter-spacing:.12em;font-size:10px;font-weight:800}
.hero-price strong{display:block;font-size:29px;margin-top:8px}
.hero-price span{font-size:12px;color:#dce2d9}
.layout{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(300px,.75fr);gap:22px;align-items:start}
.panel{background:var(--white);border:1px solid var(--line);border-radius:18px;padding:25px;box-shadow:0 10px 30px rgba(36,53,43,.045);margin-bottom:20px}
.panel h2{font-size:20px;color:var(--olive);margin:0 0 8px}
.sub{color:var(--muted);font-size:13px;line-height:1.6}
.spec-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:20px}
.spec{background:#f6f5ef;border-radius:12px;padding:14px}
.spec small{display:block;color:var(--muted);font-size:10px;text-transform:uppercase;letter-spacing:.08em}
.spec strong{display:block;color:var(--olive);margin-top:7px;font-size:14px}
.price-card{border:1px solid var(--line);border-radius:14px;padding:17px;margin-top:13px}
.price-line{display:flex;justify-content:space-between;gap:12px;margin:10px 0;font-size:13px;color:#55594f}
.price-line strong{color:var(--ink);text-align:right}
.price-total{border-top:1px solid var(--line);padding-top:15px;margin-top:15px;font-size:15px}
.price-total strong{color:var(--olive);font-size:21px}
.saving{background:#edf2e9;border:1px solid #d8e4d2;border-radius:12px;padding:15px;margin-top:14px}
.saving strong{color:#365a3d}
.saving p{font-size:12px;color:#60715d;line-height:1.55;margin:6px 0 0}
.demo-note{font-size:11px;color:var(--muted);line-height:1.5;margin-top:12px}
.unit-list{display:grid;gap:10px;margin-top:16px}
.unit-option{display:flex;align-items:center;gap:12px;padding:14px;border:1px solid var(--line);border-radius:12px;cursor:pointer}
.unit-option:has(input:checked){border-color:var(--gold);background:#faf7ef}
.unit-option input{accent-color:var(--olive)}
.unit-info{flex:1}
.unit-name{font-weight:750;color:var(--olive)}
.unit-meta{font-size:12px;color:var(--muted);margin-top:4px}
.unit-price{font-weight:800;color:var(--olive);white-space:nowrap}
.empty-state{padding:20px;border:1px dashed #c9c8ba;border-radius:13px;background:#faf9f4}
.empty-state strong{color:var(--olive)}
.empty-state p{font-size:13px;line-height:1.6;color:var(--muted);margin-bottom:0}
.method{border:1px solid var(--line);border-radius:15px;padding:18px;margin-top:14px;cursor:pointer;transition:.2s}
.method:has(input:checked){border-color:var(--gold);background:#faf8f1;box-shadow:0 0 0 1px var(--gold)}
.method-head{display:flex;align-items:center;gap:12px}
.method input{accent-color:var(--olive)}
.method strong{color:var(--olive)}
.method p{font-size:12px;line-height:1.6;color:var(--muted);margin:9px 0 0 27px}
.method-badge{margin-left:auto;font-size:10px;background:#edf2e9;color:#456448;padding:6px 9px;border-radius:30px;font-weight:800}
.negotiation-box{display:none;margin:15px 0 0 27px;padding-top:16px;border-top:1px solid var(--line);cursor:default}
.method:has(input[value="negotiation"]:checked) .negotiation-box{display:block}
.field{margin-bottom:14px}
.field label{display:block;font-size:12px;font-weight:750;color:var(--olive);margin-bottom:7px}
.field input,.field textarea,.field select{width:100%;border:1px solid var(--line);border-radius:10px;padding:12px;background:#fffefa;color:var(--ink);font:inherit;font-size:13px}
.field textarea{min-height:90px;resize:vertical}
.offer-summary{padding:13px;background:#f5f4ed;border-radius:10px;font-size:12px;color:var(--muted);line-height:1.6}
.primary-btn{display:block;width:100%;border:0;border-radius:11px;background:var(--olive);color:white;padding:15px;font-size:14px;font-weight:800;cursor:pointer;margin-top:18px}
.primary-btn:hover{background:var(--olive2)}
.primary-btn:disabled{opacity:.5;cursor:not-allowed}
.status{font-size:13px;color:var(--olive2);margin-top:13px;min-height:20px;line-height:1.5}
.developer-card{display:flex;gap:13px;align-items:center;margin-top:17px;padding-top:16px;border-top:1px solid var(--line)}
.developer-mark{height:43px;width:43px;border-radius:12px;background:#e9ede4;color:var(--olive);display:grid;place-items:center;font-weight:850}
.developer-card strong{display:block;color:var(--olive);font-size:13px}
.developer-card small{color:var(--muted);font-size:11px}
@media(max-width:850px){.hero,.layout{grid-template-columns:1fr}.photo-wrap{height:320px}.spec-grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:480px){.purchase-shell{padding:20px 14px 55px}.panel{padding:18px}.photo-wrap{height:270px}.hero-side{padding:21px}.topbar{margin-bottom:25px}}
</style>
</head>
<body>
<main class="purchase-shell">
  <nav class="topbar">
    <div class="brand">RealIQ</div>
    <a class="back-link" id="backLink" href="/inventory">← Back to property</a>
  </nav>

  <header class="heading">
    <div class="eyebrow">A more considered way to buy</div>
    <h1>Your property. Your next move.</h1>
    <p>Review the property, understand the pricing and choose how you want to proceed.</p>
  </header>

  <section class="hero">
    <div class="photo-wrap">
      <img id="propertyImage" alt="Selected property">
      <div class="photo-overlay">
        <span class="photo-tag" id="propertyTypeTag">Featured property</span>
        <h2 id="heroTitle">Your selected property</h2>
        <p id="heroLocation">Loading property details…</p>
      </div>
    </div>
    <aside class="hero-side">
      <div>
        <div class="eyebrow">The RealIQ purchase experience</div>
        <h3>Make an informed property decision.</h3>
        <p>Compare available pricing, explore direct-purchase savings or put forward your own offer to the developer.</p>
      </div>
      <div class="hero-price">
        <small>Property asking price</small>
        <strong id="heroPrice">—</strong>
        <span id="heroPriceNote">Based on the published listing</span>
      </div>
    </aside>
  </section>

  <div class="layout">
    <div>
      <section class="panel">
        <div class="eyebrow">01 · Property overview</div>
        <h2 id="overviewTitle">Property details</h2>
        <p class="sub" id="propertyDescription">Loading the selected property's information…</p>
        <div class="spec-grid" id="specGrid"></div>
        <div class="developer-card">
          <div class="developer-mark">R</div>
          <div><strong id="developerName">Developer information</strong><small>Property developer</small></div>
        </div>
      </section>

      <section class="panel">
        <div class="eyebrow">02 · Inventory</div>
        <h2>Choose your preferred unit</h2>
        <p class="sub">Pricing and availability are based on the developer's current inventory.</p>
        <div id="unitList" class="unit-list">
          <div class="empty-state"><strong>Preparing your property details</strong><p>Checking available units…</p></div>
        </div>
      </section>

      <section class="panel">
        <div class="eyebrow">03 · Purchase preference</div>
        <h2>How would you like to proceed?</h2>
        <p class="sub">Choose a direct-purchase route or discuss a tailored deal with the developer.</p>

        <label class="method">
          <div class="method-head">
            <input type="radio" name="transactionType" value="direct_booking" checked>
            <strong>Direct Booking</strong>
            <span class="method-badge">Illustrative savings</span>
          </div>
          <p>Choose a unit and proceed at the listed terms. Explore the indicative direct-purchase savings shown in the price breakdown.</p>
        </label>

        <label class="method" id="negotiationMethod">
          <div class="method-head">
            <input type="radio" name="transactionType" value="negotiation">
            <strong>Negotiate with Developer</strong>
            <span class="method-badge">Your offer</span>
          </div>
          <p>Put forward your preferred purchase price, explain your expectations and let the developer review your proposal.</p>

          <div class="negotiation-box">
            <div class="field">
              <label for="offerAmount">Your proposed purchase price (INR)</label>
              <input type="number" id="offerAmount" min="1" step="10000" placeholder="Enter your offer amount">
            </div>
            <div class="field">
              <label for="offerReason">Why are you proposing this price?</label>
              <textarea id="offerReason" placeholder="For example: I am ready to proceed quickly and would like to discuss the overall price, payment milestones or included amenities."></textarea>
            </div>
            <div class="field">
              <label for="responseTime">Preferred response timeline</label>
              <select id="responseTime">
                <option value="Flexible">Flexible</option>
                <option value="Within 24 hours">Within 24 hours</option>
                <option value="Within 2–3 days">Within 2–3 days</option>
                <option value="Within a week">Within a week</option>
              </select>
            </div>
            <div class="offer-summary" id="offerSummary">Your proposed offer summary will appear here.</div>
          </div>
        </label>

        <button class="primary-btn" id="continuePurchase" disabled>Continue with selected option</button>
        <div class="status" id="statusMessage" role="status"></div>
      </section>
    </div>

    <aside>
      <section class="panel">
        <div class="eyebrow">04 · Price intelligence</div>
        <h2>Your price breakdown</h2>
        <p class="sub">Understand the asking price and possible savings before you proceed.</p>
        <div class="price-card">
          <div class="price-line"><span>Published asking price</span><strong id="listedPrice">—</strong></div>
          <div class="price-line"><span>Lowest available unit</span><strong id="lowestPrice">Checking…</strong></div>
          <div class="price-line"><span>Indicative direct discount</span><strong id="discountValue">—</strong></div>
          <div class="price-line price-total"><span>Estimated direct price</span><strong id="directPrice">—</strong></div>
        </div>
        <div class="saving">
          <strong id="savingTitle">Explore direct-purchase savings</strong>
          <p id="savingText">A demo estimate will be shown once the property price is loaded.</p>
        </div>
        <p class="demo-note">Demo pricing only: the illustrative discount is not a developer-approved offer, final quote or guarantee. Taxes, registration, stamp duty and other charges may apply.</p>
      </section>

      <section class="panel">
        <div class="eyebrow">Why RealIQ</div>
        <h2>A clearer purchase journey</h2>
        <p class="sub">Keep your selected property in context while reviewing inventory, discussing terms and progressing towards a booking.</p>
        <div class="price-line"><span>Property context</span><strong>Preserved</strong></div>
        <div class="price-line"><span>Purchase options</span><strong>Two routes</strong></div>
        <div class="price-line"><span>Developer discussion</span><strong>Property-specific</strong></div>
      </section>
    </aside>
  </div>
</main>

<script>
(() => {
  const params = new URLSearchParams(location.search);
  const propertyId = Number(params.get('property_id'));
  const $ = id => document.getElementById(id);
  const money = value => value == null || !Number.isFinite(Number(value))
    ? 'Price on request'
    : new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(Number(value));

  let property = null;
  let units = [];
  let selectedUnitId = null;
  const demoDiscountRate = 0.03;

  function findImage(data) {
    const keys = ['cover_image_url','main_image_url','image_url','thumbnail_url','image','cover_image','photo_url','property_image'];
    for (const key of keys) {
      const value = data?.[key];
      if (typeof value === 'string' && value.trim()) return value;
    }
    for (const key of ['images','photos','gallery','property_images']) {
      const list = data?.[key];
      if (Array.isArray(list) && list.length) {
        const first = list[0];
        if (typeof first === 'string') return first;
        if (first && typeof first === 'object') {
          const candidate = first.url || first.image_url || first.src;
          if (candidate) return candidate;
        }
      }
    }
    return null;
  }

  function setText(id, value, fallback='Not specified') {
    $(id).textContent = value == null || value === '' ? fallback : String(value);
  }

  function renderSpecs() {
    const specs = [
      ['Property type', property.property_type],
      ['Bedrooms', property.bedrooms == null ? null : `${property.bedrooms} BHK`],
      ['Bathrooms', property.bathrooms],
      ['Area', property.area_sqft ? `${Number(property.area_sqft).toLocaleString('en-IN')} sq.ft.` : null],
      ['Locality', property.locality],
      ['Project', property.project_name],
      ['Possession', property.possession_status || property.construction_status],
      ['Furnishing', property.furnishing_status]
    ].filter(([,value]) => value != null && value !== '');
    $('specGrid').innerHTML = specs.map(([label,value]) =>
      `<div class="spec"><small>${label}</small><strong>${String(value)}</strong></div>`
    ).join('') || '<div class="spec"><small>Details</small><strong>Contact developer</strong></div>';
  }

  function renderPricing() {
    const base = Number(property.price_inr || 0);
    const unitPrices = units.map(unit => Number(unit.price_inr)).filter(value => value > 0);
    const lowest = unitPrices.length ? Math.min(...unitPrices) : null;
    const reference = lowest || base;
    const discount = reference > 0 ? Math.round(reference * demoDiscountRate) : 0;
    const estimated = reference > 0 ? reference - discount : 0;

    setText('heroPrice', base > 0 ? money(base) : 'Price on request');
    setText('listedPrice', base > 0 ? money(base) : 'Price on request');
    setText('lowestPrice', lowest ? money(lowest) : (units.length ? 'Price on request' : 'Awaiting inventory'));
    setText('discountValue', discount ? `−${money(discount)} (3% demo)` : 'Not available');
    setText('directPrice', estimated ? money(estimated) : 'Awaiting quote');
    setText('savingTitle', discount ? `Illustrative saving: ${money(discount)}` : 'Direct-purchase offer');
    setText('savingText', discount
      ? `For demonstration, a 3% indicative discount is applied to ${lowest ? 'the lowest available unit price' : 'the published asking price'}. Actual savings require developer approval.`
      : 'The developer has not published a usable unit price yet. A final direct-purchase quote can be requested when pricing is confirmed.');
  }

  function renderUnits() {
    if (!units.length) {
      $('unitList').innerHTML = `<div class="empty-state">
        <strong>Inventory availability is being confirmed</strong>
        <p>This demo property does not currently have an available purchasable unit. You can still review the property and prepare a negotiation proposal. A transaction will only be created after the developer confirms an actual available unit.</p>
      </div>`;
      $('continuePurchase').disabled = true;
      $('continuePurchase').textContent = 'Awaiting available inventory';
      return;
    }

    $('unitList').innerHTML = units.map((unit,index) => {
      const name = unit.item_type === 'single' ? 'Entire property' : `Unit ${unit.unit_code || unit.id}`;
      const details = [
        unit.bedrooms == null ? null : `${unit.bedrooms} bedrooms`,
        unit.area_sqft == null ? null : `${Number(unit.area_sqft).toLocaleString('en-IN')} sq.ft.`
      ].filter(Boolean).join(' · ');
      return `<label class="unit-option">
        <input type="radio" name="inventoryItem" value="${unit.id}" ${index === 0 ? 'checked' : ''}>
        <span class="unit-info"><span class="unit-name">${name}</span><span class="unit-meta">${details || 'Available unit'}</span></span>
        <span class="unit-price">${money(unit.price_inr)}</span>
      </label>`;
    }).join('');
    selectedUnitId = units[0].id;
    $('continuePurchase').disabled = false;
    $('continuePurchase').textContent = 'Continue with selected option';
    $('unitList').querySelectorAll('input').forEach(input => input.addEventListener('change', () => {
      selectedUnitId = Number(input.value);
      renderPricing();
    }));
  }

  function updateOfferSummary() {
    const amount = Number($('offerAmount').value);
    const reason = $('offerReason').value.trim();
    const timeline = $('responseTime').value;
    $('offerSummary').textContent = amount > 0
      ? `Your proposed price: ${money(amount)} · Preferred response: ${timeline}${reason ? ' · Reason: ' + reason : ''}`
      : 'Enter your proposed price to preview your offer summary.';
  }

  async function load() {
    if (!Number.isInteger(propertyId) || propertyId < 1) {
      $('unitList').textContent = 'Invalid property. Return to inventory and select a property.';
      return;
    }
    $('backLink').href = `/property/${propertyId}`;

    try {
      const [propertyResponse, unitsResponse] = await Promise.all([
        fetch(`/api/buyer/inventory/${propertyId}`,{headers:{Accept:'application/json'}}),
        fetch(`/api/buyer/inventory/${propertyId}/items`,{headers:{Accept:'application/json'}})
      ]);
      if (!propertyResponse.ok) throw new Error('This property is unavailable or could not be loaded.');
      property = await propertyResponse.json();
      units = unitsResponse.ok ? await unitsResponse.json() : [];
      if (!Array.isArray(units)) units = [];
      units = units.filter(unit => unit.availability_status === 'available');

      const title = property.title || 'Selected property';
      const location = [property.locality,property.city,property.state].filter(Boolean).join(', ');
      setText('heroTitle',title);
      setText('overviewTitle',title);
      setText('heroLocation',location,'Location details pending');
      setText('propertyDescription',property.description || property.property_description,'Property information supplied by the developer. Contact the developer for additional details.');
      setText('developerName',property.developer_name,'Developer details pending');
      setText('propertyTypeTag',property.property_type || 'Featured property');
      const image = findImage(property);
      if (image) {
        $('propertyImage').src = image;
        $('propertyImage').style.display = 'block';
      }
      renderSpecs();
      renderUnits();
      renderPricing();
    } catch(error) {
      $('unitList').innerHTML = `<div class="empty-state"><strong>Property details unavailable</strong><p>${error.message}</p></div>`;
      $('continuePurchase').disabled = true;
    }
  }

  $('offerAmount').addEventListener('input',updateOfferSummary);
  $('offerReason').addEventListener('input',updateOfferSummary);
  $('responseTime').addEventListener('change',updateOfferSummary);

  $('continuePurchase').addEventListener('click',async()=>{
    if (!property || !selectedUnitId) {
      $('statusMessage').textContent = 'A real available unit must be confirmed before a transaction can be created.';
      return;
    }
    const type = document.querySelector('input[name="transactionType"]:checked')?.value;
    const amount = Number($('offerAmount').value);
    if (type === 'negotiation' && (!amount || amount <= 0)) {
      $('statusMessage').textContent = 'Enter your proposed negotiation price first.';
      $('offerAmount').focus();
      return;
    }

    const button = $('continuePurchase');
    button.disabled = true;
    $('statusMessage').textContent = 'Preparing your property transaction…';

    try {
      const response = await fetch('/api/transactions',{
        method:'POST',
        headers:{'Content-Type':'application/json',Accept:'application/json'},
        body:JSON.stringify({
          property_listing_id:propertyId,
          inventory_item_id:selectedUnitId,
          transaction_type:type
        })
      });

      if (response.status === 401 || response.status === 403) {
        const next = `/buyer-purchase.html?property_id=${propertyId}`;
        location.assign(`/buyer/login?property_id=${propertyId}&next=${encodeURIComponent(next)}`);
        return;
      }

      const result = await response.json().catch(()=>({}));
      if (!response.ok) throw new Error(result.detail || 'Could not create your transaction.');
      const transactionId = result.id ?? result.transaction_id;
      if (!transactionId) throw new Error('The transaction response did not include its ID.');

      if (type === 'negotiation') {
        const offerResponse = await fetch(`/api/transactions/${transactionId}/offers`,{
          method:'POST',
          headers:{'Content-Type':'application/json',Accept:'application/json'},
          body:JSON.stringify({amount,currency:'INR'})
        });
        const offerResult = await offerResponse.json().catch(()=>({}));
        if (!offerResponse.ok) throw new Error(offerResult.detail || 'Transaction created, but your offer could not be submitted.');
        $('statusMessage').textContent = `Your negotiation transaction and offer have been submitted. Reference: ${transactionId}.`;
      } else {
        $('statusMessage').textContent = `Your direct-booking transaction has been created. Reference: ${transactionId}. The inventory hold and booking confirmation are the next steps.`;
      }
      button.textContent = 'Transaction created';
    } catch(error) {
      $('statusMessage').textContent = error.message || 'Something went wrong.';
      button.disabled = false;
    }
  });

  load();
})();
</script>
</body>
</html>
"""

Path("buyer-purchase.html").write_text(page, encoding="utf-8")
print("Premium property purchase experience updated.")
