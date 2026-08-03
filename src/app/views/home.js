/**
 * Home: the 675 hero, the apartments strip (live from the Rooms CMS
 * collection), a Porto teaser, and preview strips for any other Wix
 * solutions the site has installed (events, journal, shop, bookings).
 * Nothing is invented — every tile is live Wix content or an honest
 * owner-facing setup panel.
 */

import { queryProducts } from "../../rest/wix-store-catalog.js";
import { queryServices, mediaUrl } from "../../rest/wix-bookings-services.js";
import { queryPosts } from "../../rest/wix-blog.js";
import { queryEvents } from "../../rest/wix-events-browse.js";
import { fetchRooms, cmsImageUrl } from "./stay.js";
import { el, mount, formatDate, skeleton, emptyState } from "../dom.js";
import { SITE_NAME, SITE_WORDMARK, SITE_LOCATION, SITE_TAGLINE, DASHBOARD, BOOKING_URL } from "../config.js";

function tile(href, imgUrl, meta, title) {
  return el(
    "a",
    { class: "tile", href },
    el("div", { class: "tile-media" }, imgUrl ? el("img", { src: imgUrl, alt: "", loading: "lazy" }) : el("div", { class: "card-media-fallback" }, "·")),
    el("div", { class: "tile-body" }, meta && el("p", { class: "card-meta" }, meta), el("h3", { class: "tile-title" }, title)),
  );
}

const EXTRA_STRIPS = {
  events: {
    title: "Upcoming events",
    href: "#/events",
    link: "All events",
    async load() {
      const { events } = await queryEvents({ limit: 4 });
      return events.map((ev) =>
        tile(`#/events/${encodeURIComponent(ev.slug)}`, ev.mainImage?.url, ev.dateAndTimeSettings?.formatted?.dateAndTime || "", ev.title),
      );
    },
  },
  journal: {
    title: "From the journal",
    href: "#/journal",
    link: "All posts",
    async load() {
      const { posts } = await queryPosts({ limit: 3 });
      return posts.map((p) => tile(`#/journal/${encodeURIComponent(p.slug)}`, p.media?.wixMedia?.image?.url, formatDate(p.firstPublishedDate), p.title));
    },
  },
  shop: {
    title: "From the shop",
    href: "#/shop",
    link: "Browse all",
    async load() {
      const { products } = await queryProducts({ limit: 4 });
      return products.map((p) =>
        tile(`#/shop/p/${encodeURIComponent(p.slug)}`, p.media?.main?.image?.url, p.actualPriceRange?.minValue?.formattedAmount || "", p.name),
      );
    },
  },
  book: {
    title: "Experiences to book",
    href: "#/book",
    link: "See all",
    async load() {
      const { services } = await queryServices({ limit: 4 });
      return services
        .filter((s) => s.type !== "COURSE")
        .slice(0, 4)
        .map((s) => tile(`#/book/${encodeURIComponent(s.id)}`, s.media?.items?.[0]?.image ? mediaUrl(s.media.items[0].image) : null, s.tagLine || "", s.name));
    },
  },
};

function strip(index, { title, href, link, load }) {
  const body = el("div", { class: "tile-row" }, skeleton("media"), skeleton("media"), skeleton("media"));
  const section = el(
    "section",
    { class: "strip reveal" },
    el("div", { class: "strip-head" }, el("h2", { class: "strip-title" }, el("span", { class: "strip-index" }, index), title), el("a", { class: "strip-link", href }, link)),
    body,
  );
  load()
    .then((tiles) => {
      if (tiles.length) mount(body, tiles);
      else section.remove();
    })
    .catch(() => section.remove());
  return section;
}

export function renderHome(container, capabilities) {
  const hero = el(
    "section",
    { class: "hero" },
    el("p", { class: "eyebrow reveal" }, SITE_LOCATION),
    el("h1", { class: "hero-title hero-numeral reveal" }, SITE_NAME),
    el("p", { class: "hero-wordmark reveal" }, SITE_WORDMARK),
    el("p", { class: "hero-sub reveal" }, SITE_TAGLINE),
    el(
      "div",
      { class: "hero-actions reveal" },
      BOOKING_URL && el("a", { class: "btn btn-primary", href: BOOKING_URL, target: "_blank", rel: "noopener" }, "Book your stay"),
      el("a", { class: "btn btn-ghost", href: "#/stay" }, "The apartments"),
      el("a", { class: "btn btn-ghost", href: "#/porto" }, "Discover Porto"),
    ),
  );

  // Apartments strip — live from the Rooms collection; a setup panel when empty.
  const roomsBody = el("div", { class: "tile-row" }, skeleton("media"), skeleton("media"), skeleton("media"));
  const roomsStrip = el(
    "section",
    { class: "strip reveal" },
    el("div", { class: "strip-head" }, el("h2", { class: "strip-title" }, el("span", { class: "strip-index" }, "01"), "The apartments"), el("a", { class: "strip-link", href: "#/stay" }, "See all six")),
    roomsBody,
  );
  fetchRooms(6)
    .then((rooms) => {
      if (rooms.length) {
        mount(
          roomsBody,
          rooms.map((r) => {
            const facts = [r.sleeps && `Sleeps ${r.sleeps}`, r.size].filter(Boolean).join(" · ");
            return tile(`#/stay/${encodeURIComponent(r._id)}`, cmsImageUrl(r.image), facts, r.title || "Apartment");
          }),
        );
      } else {
        mount(
          roomsBody,
          emptyState({
            title: "Add your six apartments",
            copy: 'Create a "Rooms" collection in the Wix CMS and they appear here instantly.',
            linkHref: DASHBOARD.cms,
            linkLabel: "Open CMS in Wix",
          }),
        );
      }
    })
    .catch(() => {
      mount(
        roomsBody,
        emptyState({
          title: "Add your six apartments",
          copy: 'Create a "Rooms" collection in the Wix CMS (Show content: Everyone) and they appear here instantly.',
          linkHref: DASHBOARD.cms,
          linkLabel: "Open CMS in Wix",
        }),
      );
    });

  const portoStrip = el(
    "section",
    { class: "strip reveal porto-banner" },
    el("p", { class: "eyebrow" }, "The city"),
    el("h2", { class: "porto-banner-title" }, "Porto, from our doorstep"),
    el("p", { class: "section-sub" }, "Casa da Música, Serralves, the Ribeira, and the Atlantic at Foz — a short guide to the city we call home."),
    el("a", { class: "btn btn-ghost", href: "#/porto" }, "Read the guide"),
  );

  const extras = Object.entries(EXTRA_STRIPS)
    .filter(([name]) => capabilities[name]?.installed && (capabilities[name].count ?? 1) !== 0)
    .map(([, def], i) => strip(String(i + 2).padStart(2, "0"), def));

  mount(container, hero, roomsStrip, portoStrip, extras);
}
