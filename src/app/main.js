/**
 * App shell: hash router + navigation. Stay and Porto are always present
 * (they're the hotel's core); Shop / Book / Events / Journal appear only
 * when the matching Wix solution is detected on the site. Everything
 * renders into #view.
 */

import { detectCapabilities } from "./capabilities.js";
import { el, mount } from "./dom.js";
import { SITE_NAME, SITE_WORDMARK, SITE_LOCATION } from "./config.js";
import { renderHome } from "./views/home.js";
import { renderStay, renderRoom } from "./views/stay.js";
import { renderPorto } from "./views/porto.js";
import { renderShop, renderProduct, onCartChange, refreshCart, cartItemCount, openCartDrawer, closeCartDrawer } from "./views/shop.js";
import { renderBook, renderService } from "./views/book.js";
import { renderJournal, renderPost } from "./views/journal.js";
import { renderEvents, renderEvent } from "./views/events.js";

const view = document.getElementById("view");
const navHost = document.getElementById("nav");
const brand = document.getElementById("brand");
let capabilities = { shop: { installed: false }, book: { installed: false }, journal: { installed: false }, events: { installed: false } };

const NAV = [
  { name: "stay", label: "Stay", href: "#/stay", always: true },
  { name: "porto", label: "Porto", href: "#/porto", always: true },
  { name: "book", label: "Experiences", href: "#/book" },
  { name: "events", label: "Events", href: "#/events" },
  { name: "journal", label: "Journal", href: "#/journal" },
  { name: "shop", label: "Shop", href: "#/shop" },
];

function renderNav() {
  const links = NAV.filter((item) => item.always || capabilities[item.name]?.installed).map((item) =>
    el("a", { class: "nav-link", href: item.href, dataset: { nav: item.name } }, item.label),
  );
  const cartBtn = capabilities.shop?.installed
    ? el(
        "button",
        { class: "nav-link cart-btn", id: "cart-btn", "aria-label": "Open cart", onclick: openCartDrawer },
        "Cart",
        el("span", { class: "cart-count", id: "cart-count", hidden: true }, "0"),
      )
    : null;
  mount(navHost, links, cartBtn);
  markActive();
}

function markActive() {
  const section = (location.hash || "#/").split("/")[1] || "";
  navHost.querySelectorAll(".nav-link[data-nav]").forEach((a) => {
    a.classList.toggle("nav-active", a.dataset.nav === section);
  });
}

function updateCartBadge(cart) {
  const badge = document.getElementById("cart-count");
  if (!badge) return;
  const n = cartItemCount(cart);
  badge.textContent = String(n);
  badge.hidden = n === 0;
}

function notFound() {
  mount(view, el("div", { class: "empty-state" }, el("p", { class: "empty-title" }, "Page not found"), el("a", { class: "empty-link", href: "#/" }, "Back home")));
}

const routes = [
  { pattern: /^#?\/?$/, handler: () => renderHome(view, capabilities) },
  { pattern: /^#\/stay$/, handler: () => renderStay(view) },
  { pattern: /^#\/stay\/([^/]+)$/, handler: (m) => renderRoom(view, decodeURIComponent(m[1])) },
  { pattern: /^#\/porto$/, handler: () => renderPorto(view) },
  { pattern: /^#\/shop$/, guard: "shop", handler: () => renderShop(view) },
  { pattern: /^#\/shop\/c\/([^/]+)$/, guard: "shop", handler: (m) => renderShop(view, { categorySlug: decodeURIComponent(m[1]) }) },
  { pattern: /^#\/shop\/p\/([^/]+)$/, guard: "shop", handler: (m) => renderProduct(view, decodeURIComponent(m[1])) },
  { pattern: /^#\/book$/, guard: "book", handler: () => renderBook(view) },
  { pattern: /^#\/book\/([^/]+)$/, guard: "book", handler: (m) => renderService(view, decodeURIComponent(m[1])) },
  { pattern: /^#\/journal$/, guard: "journal", handler: () => renderJournal(view) },
  { pattern: /^#\/journal\/c\/([^/]+)$/, guard: "journal", handler: (m) => renderJournal(view, { categorySlug: decodeURIComponent(m[1]) }) },
  { pattern: /^#\/journal\/([^/]+)$/, guard: "journal", handler: (m) => renderPost(view, decodeURIComponent(m[1])) },
  { pattern: /^#\/events$/, guard: "events", handler: () => renderEvents(view) },
  { pattern: /^#\/events\/([^/]+)$/, guard: "events", handler: (m) => renderEvent(view, decodeURIComponent(m[1])) },
];

function route() {
  closeCartDrawer();
  markActive();
  window.scrollTo({ top: 0 });
  const hash = location.hash || "#/";
  for (const r of routes) {
    const m = hash.match(r.pattern);
    if (!m) continue;
    if (r.guard && capabilities[r.guard]?.installed === false) break;
    r.handler(m);
    return;
  }
  notFound();
}

async function boot() {
  mount(
    brand,
    el("span", { class: "brand-numeral" }, SITE_NAME),
    el("span", { class: "brand-word" }, SITE_WORDMARK),
  );
  document.title = `${SITE_NAME} — ${SITE_WORDMARK} · ${SITE_LOCATION}`;
  mount(view, el("div", { class: "boot-loading" }, el("div", { class: "skeleton skeleton-line" }), el("div", { class: "skeleton skeleton-media" })));

  // Detect which Wix solutions are live before first paint of the nav/home —
  // results are session-cached, so this costs one round trip per session.
  capabilities = await detectCapabilities();
  renderNav();
  route();

  if (capabilities.shop?.installed) {
    onCartChange(updateCartBadge);
    refreshCart().catch(() => {});
    // Returning from hosted checkout places the order and empties the cart —
    // re-fetch when the tab becomes visible again.
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") refreshCart().catch(() => {});
    });
  }
}

window.addEventListener("hashchange", route);
boot();
