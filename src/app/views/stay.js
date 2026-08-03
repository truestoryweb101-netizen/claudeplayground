/**
 * Stay: the apartments and house facilities, read live from Wix CMS
 * collections (see config.js for the collection IDs and field conventions).
 * The owner edits everything in the dashboard; nothing is hardcoded here.
 * A missing collection or unset read permission shows a setup panel with
 * the exact steps, never invented rooms.
 */

import { queryDataItems, getDataItem, countDataItems } from "../../rest/wix-cms.js";
import { el, mount, skeletonGrid, skeleton, emptyState, errorPanel } from "../dom.js";
import { ROOMS_COLLECTION, FACILITIES_COLLECTION, DASHBOARD, BOOKING_URL, CONTACT_EMAIL, SITE_NAME } from "../config.js";

/** Resolve a CMS image field (wix:image:// URI, bare handle, url, or object). */
export function cmsImageUrl(value) {
  const raw = typeof value === "string" ? value : value?.url || value?.src || value?.id;
  if (!raw) return null;
  if (raw.startsWith("http")) return raw;
  if (raw.startsWith("wix:image://")) {
    const stripped = raw.slice("wix:image://".length).replace(/^v1\//, "");
    return `https://static.wixstatic.com/media/${stripped.split("#")[0].split("/")[0]}`;
  }
  return `https://static.wixstatic.com/media/${raw}`;
}

const ROOM_SORT = [{ fieldName: "order", order: "ASC" }];

export async function fetchRooms(limit = 100) {
  const { items } = await queryDataItems(ROOMS_COLLECTION, { sort: ROOM_SORT, limit });
  return items;
}

function setupPanel(err) {
  const permissionIssue = err?.status === 403;
  return emptyState({
    title: permissionIssue ? "Almost there — one permission to grant" : "Set up your apartments",
    copy: permissionIssue
      ? `The "${ROOMS_COLLECTION}" collection exists but visitors can't read it yet. In the dashboard open CMS → ${ROOMS_COLLECTION} → More Actions → Permissions & Privacy and set "Show content" to Everyone.`
      : `Create a CMS collection called "${ROOMS_COLLECTION}" in your Wix dashboard, add one item per apartment (title, description, image, sleeps, size, amenities), and set its "Show content" permission to Everyone. The rooms appear here instantly.`,
    linkHref: DASHBOARD.cms,
    linkLabel: "Open CMS in Wix",
  });
}

function bookingActions(room) {
  const actions = [];
  if (BOOKING_URL) {
    actions.push(el("a", { class: "btn btn-primary", href: BOOKING_URL, target: "_blank", rel: "noopener" }, "Book your stay"));
  }
  if (CONTACT_EMAIL) {
    const subject = encodeURIComponent(`${SITE_NAME} — enquiry${room?.title ? `: ${room.title}` : ""}`);
    actions.push(el("a", { class: "btn btn-ghost", href: `mailto:${CONTACT_EMAIL}?subject=${subject}` }, "Enquire"));
  }
  return actions.length ? el("div", { class: "hero-actions room-actions" }, actions) : null;
}

function roomFacts(room) {
  const facts = [];
  if (room.sleeps) facts.push(`Sleeps ${room.sleeps}`);
  if (room.size) facts.push(room.size);
  return facts.length ? el("p", { class: "card-meta" }, facts.join(" · ")) : null;
}

function roomCard(room) {
  const img = cmsImageUrl(room.image);
  return el(
    "a",
    { class: "card room-card", href: `#/stay/${encodeURIComponent(room._id)}` },
    el("div", { class: "card-media room-media" }, img ? el("img", { src: img, alt: room.title || "Apartment", loading: "lazy" }) : el("div", { class: "card-media-fallback" }, SITE_NAME)),
    el(
      "div",
      { class: "card-body" },
      roomFacts(room),
      el("h3", { class: "card-title" }, room.title || "Apartment"),
      room.description && el("p", { class: "card-sub" }, room.description),
    ),
  );
}

async function facilitiesSection() {
  try {
    const count = await countDataItems(FACILITIES_COLLECTION);
    if (!count) return null;
    const { items } = await queryDataItems(FACILITIES_COLLECTION, { sort: ROOM_SORT, limit: 50 });
    if (!items.length) return null;
    return el(
      "section",
      { class: "facilities" },
      el("h2", { class: "strip-title facilities-title" }, "Facilities"),
      el(
        "div",
        { class: "facility-grid" },
        items.map((f) =>
          el(
            "div",
            { class: "facility" },
            el("h3", { class: "facility-name" }, f.title || ""),
            f.description && el("p", { class: "facility-copy" }, f.description),
          ),
        ),
      ),
    );
  } catch {
    // Facilities collection absent or unreadable — the section simply doesn't render.
    return null;
  }
}

export async function renderStay(container) {
  mount(container, sectionHead("Stay", "Six apartments, each with its own character."), skeletonGrid(6));
  let rooms;
  try {
    rooms = await fetchRooms();
  } catch (err) {
    mount(container, sectionHead("Stay", ""), setupPanel(err));
    return;
  }
  if (!rooms.length) {
    mount(container, sectionHead("Stay", ""), setupPanel());
    return;
  }
  const facilities = await facilitiesSection();
  mount(
    container,
    sectionHead("Stay", "Six apartments, each with its own character."),
    el("div", { class: "card-grid room-grid" }, rooms.map(roomCard)),
    bookingActions(),
    facilities,
  );
}

export async function renderRoom(container, roomId) {
  mount(container, el("div", { class: "detail-loading" }, skeleton("media"), skeleton("line"), skeleton("line-short")));

  let room = null;
  try {
    room = await getDataItem(ROOMS_COLLECTION, roomId);
  } catch (err) {
    mount(container, errorPanel(err.message));
    return;
  }
  if (!room) {
    mount(container, emptyState({ title: "Apartment not found", copy: "It may have been removed.", linkHref: "#/stay", linkLabel: "Back to the apartments" }));
    return;
  }

  const img = cmsImageUrl(room.image);
  const amenities = Array.isArray(room.amenities) ? room.amenities : [];

  mount(
    container,
    el("a", { class: "back-link", href: "#/stay" }, "← Apartments"),
    el(
      "article",
      { class: "detail-grid" },
      el("div", { class: "detail-media" }, img ? el("img", { class: "room-detail-img", src: img, alt: room.title || "Apartment" }) : el("div", { class: "card-media-fallback detail-fallback" }, SITE_NAME)),
      el(
        "div",
        { class: "detail-body" },
        roomFacts(room),
        el("h1", { class: "detail-title" }, room.title || "Apartment"),
        room.description && el("p", { class: "detail-tagline" }, room.description),
        amenities.length &&
          el(
            "div",
            { class: "field" },
            el("h2", { class: "field-label" }, "Amenities"),
            el("div", { class: "chip-row chip-row-static" }, amenities.map((a) => el("span", { class: "chip chip-passive" }, String(a)))),
          ),
        bookingActions(room),
      ),
    ),
  );
}

function sectionHead(title, sub) {
  return el("header", { class: "section-head" }, el("h1", { class: "section-title" }, title), sub && el("p", { class: "section-sub" }, sub));
}
