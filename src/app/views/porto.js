/**
 * Porto: an editorial guide to the city and the Boavista neighbourhood,
 * plus the owner's own stories pulled live from the Wix Blog when installed.
 * The guide copy is general city knowledge — the hotel's own claims
 * (distances, partnerships, services) belong in CMS/blog content the owner
 * writes, not here.
 */

import { queryPosts } from "../../rest/wix-blog.js";
import { el, mount, formatDate } from "../dom.js";
import { SITE_WORDMARK } from "../config.js";

const GUIDE = [
  {
    kicker: "The neighbourhood",
    title: "Boavista",
    copy: "Wide avenues, plane trees, and the everyday rhythm of Porto away from the crowds. Boavista is where the city works, eats, and listens to music — anchored by the Rotunda da Boavista and Rem Koolhaas's Casa da Música, with the metro linking you to the whole city.",
  },
  {
    kicker: "Art & architecture",
    title: "Serralves & Casa da Música",
    copy: "Two of Portugal's great cultural institutions sit on this side of the city: the Serralves museum with its art-deco villa and gardens, and Casa da Música's concert halls. Between them, Avenida da Boavista runs all the way to the ocean.",
  },
  {
    kicker: "The historic centre",
    title: "Ribeira & Baixa",
    copy: "Down by the Douro, the Ribeira's stacked façades face the port lodges of Vila Nova de Gaia across the water. Climb from the river through Baixa for the Livraria Lello, the Clérigos tower, the azulejos of São Bento station, and the Bolhão market.",
  },
  {
    kicker: "The Atlantic",
    title: "Foz do Douro",
    copy: "Where the river meets the ocean: the lighthouse, the beach promenade, and a string of seafood restaurants. The historic tram nº 1 runs from the city centre along the riverbank to Foz — one of Europe's great short rides.",
  },
  {
    kicker: "Eat & drink",
    title: "The table",
    copy: "Francesinha for the brave, tripas à moda do Porto for the curious, petiscos and Douro wines for everyone. Across the river, the port wine cellars pour tastings above the Gaia riverside.",
  },
];

export async function renderPorto(container) {
  const guide = GUIDE.map((g, i) =>
    el(
      "article",
      { class: "guide-block reveal" },
      el("p", { class: "eyebrow" }, g.kicker),
      el("h2", { class: "guide-title" }, el("span", { class: "strip-index" }, String(i + 1).padStart(2, "0")), g.title),
      el("p", { class: "guide-copy" }, g.copy),
    ),
  );

  const stories = el("div", {});

  mount(
    container,
    el(
      "header",
      { class: "section-head porto-head" },
      el("p", { class: "eyebrow" }, "The city"),
      el("h1", { class: "section-title" }, "Porto"),
      el("p", { class: "section-sub" }, `A short guide from ${SITE_WORDMARK} — the city we call home, from our corner of Boavista to the Atlantic.`),
    ),
    el("div", { class: "guide" }, guide),
    stories,
  );

  // The owner's own city stories — live from the Wix Blog when it's installed.
  try {
    const { posts } = await queryPosts({ limit: 3 });
    if (posts.length) {
      mount(
        stories,
        el(
          "section",
          { class: "strip" },
          el(
            "div",
            { class: "strip-head" },
            el("h2", { class: "strip-title" }, "Our stories"),
            el("a", { class: "strip-link", href: "#/journal" }, "All posts"),
          ),
          el(
            "div",
            { class: "tile-row" },
            posts.map((p) =>
              el(
                "a",
                { class: "tile", href: `#/journal/${encodeURIComponent(p.slug)}` },
                el("div", { class: "tile-media" }, p.media?.wixMedia?.image?.url ? el("img", { src: p.media.wixMedia.image.url, alt: "", loading: "lazy" }) : el("div", { class: "card-media-fallback" }, "·")),
                el("div", { class: "tile-body" }, el("p", { class: "card-meta" }, formatDate(p.firstPublishedDate)), el("h3", { class: "tile-title" }, p.title)),
              ),
            ),
          ),
        ),
      );
    }
  } catch {
    /* blog not installed — the guide stands alone */
  }
}
