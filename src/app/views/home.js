/**
 * Home: a hero plus a preview strip for each live capability. Sections render
 * only for solutions that are installed; each pulls a handful of real items.
 * If nothing is connected yet, the owner sees a setup panel pointing at the
 * Wix dashboard instead of fabricated content.
 */

import { queryProducts } from "../../rest/wix-store-catalog.js";
import { queryServices, mediaUrl } from "../../rest/wix-bookings-services.js";
import { queryPosts } from "../../rest/wix-blog.js";
import { queryEvents } from "../../rest/wix-events-browse.js";
import { el, mount, formatDate, skeleton, emptyState } from "../dom.js";
import { SITE_NAME, SITE_TAGLINE, DASHBOARD } from "../config.js";

function stripHead(index, title, href, linkLabel) {
  return el(
    "div",
    { class: "strip-head" },
    el("h2", { class: "strip-title" }, el("span", { class: "strip-index" }, index), title),
    el("a", { class: "strip-link", href }, linkLabel),
  );
}

function tile(href, imgUrl, meta, title) {
  return el(
    "a",
    { class: "tile", href },
    el("div", { class: "tile-media" }, imgUrl ? el("img", { src: imgUrl, alt: "", loading: "lazy" }) : el("div", { class: "card-media-fallback" }, "·")),
    el("div", { class: "tile-body" }, meta && el("p", { class: "card-meta" }, meta), el("h3", { class: "tile-title" }, title)),
  );
}

const STRIPS = {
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
    title: "Book a session",
    href: "#/book",
    link: "See all services",
    async load() {
      const { services } = await queryServices({ limit: 4 });
      return services
        .filter((s) => s.type !== "COURSE")
        .slice(0, 4)
        .map((s) => tile(`#/book/${encodeURIComponent(s.id)}`, s.media?.items?.[0]?.image ? mediaUrl(s.media.items[0].image) : null, s.tagLine || "", s.name));
    },
  },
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
};

export function renderHome(container, capabilities) {
  const live = Object.entries(STRIPS).filter(([name]) => capabilities[name]?.installed);
  const anyContent = live.some(([name]) => (capabilities[name].count ?? 1) > 0);

  const hero = el(
    "section",
    { class: "hero" },
    el("p", { class: "eyebrow reveal" }, "Welcome"),
    el("h1", { class: "hero-title reveal" }, SITE_NAME),
    el("p", { class: "hero-sub reveal" }, SITE_TAGLINE),
    live.length > 0 &&
      el(
        "div",
        { class: "hero-actions reveal" },
        live.slice(0, 3).map(([name, strip]) => el("a", { class: "btn btn-ghost", href: strip.href }, strip.title)),
      ),
  );

  if (!live.length || !anyContent) {
    // Nothing connected or everything empty — honest owner-facing setup panel.
    mount(
      container,
      hero,
      emptyState({
        title: live.length ? "Your content will appear here" : "Connect your business apps",
        copy: live.length
          ? "This site is wired to your Wix account. Add products, services, posts, or events in the Wix dashboard and they show up here instantly — no code changes needed."
          : "Install Wix Stores, Bookings, Blog, or Events in your Wix dashboard and this site lights up with your live content automatically.",
        linkHref: DASHBOARD.home,
        linkLabel: "Open your Wix dashboard",
      }),
    );
    // Still render strips for installed-but-empty apps' sake? No — the panel covers it.
    return;
  }

  const strips = live
    .filter(([name]) => (capabilities[name].count ?? 1) !== 0)
    .map(([name, strip], i) => {
      const body = el("div", { class: "tile-row" }, skeleton("media"), skeleton("media"), skeleton("media"));
      strip
        .load()
        .then((tiles) => {
          if (tiles.length) mount(body, tiles);
          else body.closest(".strip")?.remove();
        })
        .catch(() => body.closest(".strip")?.remove());
      return el("section", { class: "strip reveal" }, stripHead(String(i + 1).padStart(2, "0"), strip.title, strip.href, strip.link), body);
    });

  mount(container, hero, strips);
}
