(() => {
  const grid = document.querySelector("#listings .listing-grid");
  if (!grid) return;

  const formatPrice = (value) => {
    if (value == null || !Number.isFinite(Number(value))) return "Price on request";
    return "₹" + new Intl.NumberFormat("en-IN", {
      maximumFractionDigits: 0
    }).format(Number(value));
  };

  const safeImageUrl = (value) => {
    if (!value || typeof value !== "string") return null;
    try {
      const url = new URL(value, window.location.origin);
      return ["http:", "https:"].includes(url.protocol) ? url.href : null;
    } catch {
      return null;
    }
  };

  function createCard(item) {
    const card = document.createElement("article");
    card.className = "listing-card rq-visible";

    const imageWrap = document.createElement("div");
    imageWrap.className = "listing-img";

    const imageUrl = safeImageUrl(item.image_url);

    if (imageUrl) {
      const image = document.createElement("img");
      image.src = imageUrl;
      image.alt = item.title || "RealIQ property";
      image.loading = "lazy";
      imageWrap.appendChild(image);
    } else {
      const placeholder = document.createElement("div");
      placeholder.className = "listing-image-placeholder";
      placeholder.textContent = "RealIQ Property";
      imageWrap.appendChild(placeholder);
    }

    const status = document.createElement("div");
    status.className = "listing-status";
    status.textContent = "Available";
    imageWrap.appendChild(status);

    const body = document.createElement("div");
    body.className = "listing-body";

    const price = document.createElement("div");
    price.className = "listing-price";
    price.textContent = formatPrice(item.price_inr);

    const location = document.createElement("div");
    location.className = "listing-loc";
    location.textContent = [item.city, item.state].filter(Boolean).join(", ");

    const title = document.createElement("h3");
    title.textContent = item.title || "Residential property";

    const metadata = document.createElement("div");
    metadata.className = "listing-meta";

    if (item.bedrooms != null) {
      const bedrooms = document.createElement("span");
      bedrooms.textContent = `${item.bedrooms} BHK`;
      metadata.appendChild(bedrooms);
    }

    if (item.area_sqft != null) {
      const area = document.createElement("span");
      area.textContent = `${Number(item.area_sqft).toLocaleString("en-IN")} sq.ft.`;
      metadata.appendChild(area);
    }

    const link = document.createElement("a");
    link.className = "listing-details-link";
    link.textContent = "View property →";

    const id = Number(item.id);
    if (Number.isSafeInteger(id) && id > 0) {
      link.href = `/property/${id}`;
    } else {
      link.href = "/buyer-enquiry.html";
    }

    body.append(price, title, location, metadata, link);
    card.append(imageWrap, body);
    return card;
  }

  async function loadHomepageInventory() {
    try {
      const response = await fetch("/api/buyer/inventory/search?page=1&page_size=12", {
        method: "GET",
        headers: { Accept: "application/json" },
        credentials: "same-origin"
      });

      if (!response.ok) return;

      const result = await response.json();
      if (!Array.isArray(result.items) || !result.items.length) return;

      const fragment = document.createDocumentFragment();
      result.items.slice(0, 10).forEach(item => {
        fragment.appendChild(createCard(item));
      });

      grid.replaceChildren(fragment);
      grid.dataset.inventoryLoaded = "true";
    } catch (error) {
      console.warn("Homepage inventory unavailable; keeping fallback cards.", error);
    }
  }

  loadHomepageInventory();
})();


