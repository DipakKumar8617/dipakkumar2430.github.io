
(() => {
  const links = [
    ["overview", "Overview", "?", "/buyer/dashboard"],
    ["discover", "Discover property", "?", "/buyer/discover"],
    ["inventory", "Live inventory", "?", "/inventory"],
    ["journey", "My buying journey", "?", "/buyer/journey"],
    ["saved", "Saved properties", "?", "/buyer-saved-properties.html"],
    ["profile", "My profile", "?", "/buyer/profile"],
    ["notifications", "Notifications", "?", "/buyer/dashboard#buyerNotificationPanel"]
  ];

  const path = location.pathname.toLowerCase();
  let active = "overview";

  if (
    path.includes("property-detail") ||
    /^\/property\//.test(path) ||
    path.includes("buyer-discover") ||
    path.includes("/buyer/discover")
  ) active = "discover";
  else if (path.includes("inventory")) active = "inventory";
  else if (path.includes("saved")) active = "saved";
  else if (path.includes("profile")) active = "profile";
  else if (path.includes("journey") || path.includes("buyer-purchase")) active = "journey";

  if (location.hash === "#buyerNotificationPanel") active = "notifications";

  function renderLink([key, label, icon, href]) {
    const current = key === active;
    const badge = key === "notifications"
      ? `<span id="buyerSidebarNotificationBadge" hidden
          style="margin-left:auto;min-width:19px;height:19px;padding:0 5px;border-radius:99px;background:#a77932;color:#fff;font-size:11px;align-items:center;justify-content:center;"></span>`
      : "";

    return `<a href="${href}" data-buyer-page="${key}"
        ${current ? 'class="active" aria-current="page"' : ""}>
        <span aria-hidden="true" style="display:inline-block;width:23px;color:#d7b875;font-size:20px">${icon}</span>
        <span>${label}</span>${badge}
      </a>`;
  }

  const existing = document.querySelector(
    ".layout > aside.sidebar, .shell > aside, .profile-shell > aside.profile-sidebar"
  );

  if (existing) {
    existing.classList.add("buyer-sidebar-enhanced");
    const nav = existing.querySelector("nav");
    if (nav) nav.innerHTML = links.map(renderLink).join("");
  } else if (
    path.includes("property-detail") ||
    /^\/property\//.test(path) ||
    path.includes("buyer-purchase")
  ) {
    const isPurchase = path.includes("buyer-purchase");
    document.body.classList.add(
      isPurchase ? "buyer-reference-purchase" : "buyer-reference-detail"
    );

    const side = document.createElement("aside");
    side.className = "buyer-reference-sidebar";
    side.innerHTML = `
      <a class="brand" href="/buyer/dashboard"><span class="brand-mark">R</span>RealIQ</a>
      <div class="tagline">LIVE ? INVEST ? BELONG</div>
      <div class="label">BUYER WORKSPACE</div>
      <nav>${links.map(renderLink).join("")}</nav>
      <p class="description">One buyer workspace for Indian residents and overseas buyers.</p>
      <a class="back" href="/buyer/dashboard">? Back to Buyer OS</a>`;
    document.body.prepend(side);
  }

  async function updateNotificationBadge() {
    const badge = document.getElementById("buyerSidebarNotificationBadge");
    if (!badge) return;

    try {
      const response = await fetch("/api/buyer/notifications/unread-count", {
        credentials: "same-origin"
      });

      if (!response.ok) return;

      const data = await response.json();
      const count = Number(data.unread_count) || 0;

      badge.textContent = count > 99 ? "99+" : String(count);
      badge.hidden = count === 0;
      badge.style.display = count ? "inline-flex" : "none";
      badge.setAttribute("aria-label", `${count} unread notifications`);
    } catch {
      // Keep the workspace usable if notifications are temporarily unavailable.
    }
  }

  updateNotificationBadge();
  window.addEventListener("focus", updateNotificationBadge);
})();
