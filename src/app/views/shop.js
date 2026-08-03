/**
 * Storefront: product grid, category filter, product detail, cart drawer,
 * Wix-hosted checkout. Wired per the Wix storefront integration rules:
 * options AND modifiers always render, add-to-cart stays gated until every
 * required selection resolves, stock is surfaced at grid/choice/variant level,
 * and checkout only ever goes through the eCom redirect session.
 */

import { queryProducts, queryProductsByCategory, getProductBySlug, queryCategories } from "../../rest/wix-store-catalog.js";
import { addToCart, getCurrentCart, updateCartItemQuantity, removeFromCart, checkout } from "../../rest/wix-store-cart.js";
import { el, mount, formatMoney, skeletonGrid, skeleton, toast, emptyState, errorPanel } from "../dom.js";
import { DASHBOARD } from "../config.js";

/* ---------------------------------------------------------------- cart UI */

const cartListeners = new Set();
let cartCache = null;

export function onCartChange(fn) {
  cartListeners.add(fn);
  if (cartCache) fn(cartCache);
}

function broadcastCart(cart) {
  cartCache = cart;
  for (const fn of cartListeners) fn(cart);
}

export async function refreshCart() {
  const cart = await getCurrentCart();
  broadcastCart(cart);
  return cart;
}

export function cartItemCount(cart = cartCache) {
  return (cart?.lineItems ?? []).reduce((sum, l) => sum + (l.quantity || 0), 0);
}

export function openCartDrawer() {
  let drawer = document.getElementById("cart-drawer");
  if (drawer) {
    drawer.classList.add("open");
    document.getElementById("cart-backdrop")?.classList.add("open");
    renderCartDrawer();
    return;
  }
  const backdrop = el("div", { id: "cart-backdrop", class: "drawer-backdrop open", onclick: closeCartDrawer });
  drawer = el("aside", { id: "cart-drawer", class: "drawer open", "aria-label": "Cart" });
  document.body.append(backdrop, drawer);
  renderCartDrawer();
}

export function closeCartDrawer() {
  document.getElementById("cart-drawer")?.classList.remove("open");
  document.getElementById("cart-backdrop")?.classList.remove("open");
}

async function renderCartDrawer() {
  const drawer = document.getElementById("cart-drawer");
  if (!drawer) return;
  mount(drawer, el("div", { class: "drawer-head" }, el("h2", {}, "Cart"), el("button", { class: "icon-btn", "aria-label": "Close cart", onclick: closeCartDrawer }, "×")), skeleton("line"), skeleton("line"));

  let cart;
  try {
    cart = await refreshCart();
  } catch (err) {
    mount(drawer, drawerHead(), errorPanel(err.message));
    return;
  }
  const lines = cart?.lineItems ?? [];
  if (!lines.length) {
    mount(drawer, drawerHead(), el("p", { class: "drawer-empty" }, "Your cart is empty."));
    return;
  }

  const list = el("div", { class: "cart-lines" });
  for (const line of lines) {
    list.appendChild(cartLine(line));
  }
  const subtotal = cart?.subtotal?.formattedAmount || cart?.subtotal?.formattedConvertedAmount || "";
  const footer = el(
    "div",
    { class: "drawer-foot" },
    subtotal && el("div", { class: "cart-subtotal" }, el("span", {}, "Subtotal"), el("span", {}, subtotal)),
    el(
      "button",
      {
        class: "btn btn-primary btn-block",
        onclick: async (e) => {
          const btn = e.currentTarget;
          btn.disabled = true;
          btn.textContent = "Preparing checkout…";
          try {
            window.location.href = await checkout();
          } catch (err) {
            toast(err.message);
            btn.disabled = false;
            btn.textContent = "Checkout";
          }
        },
      },
      "Checkout",
    ),
  );
  mount(drawer, drawerHead(), list, footer);

  function drawerHead() {
    return el("div", { class: "drawer-head" }, el("h2", {}, "Cart"), el("button", { class: "icon-btn", "aria-label": "Close cart", onclick: closeCartDrawer }, "×"));
  }
}

function cartLine(line) {
  const details = (line.descriptionLines ?? [])
    .map((d) => {
      const name = d.name?.original;
      const value = d.plainText?.original ?? d.colorInfo?.original;
      return name && value ? `${name}: ${value}` : value || null;
    })
    .filter(Boolean)
    .join(" · ");

  const qty = el("input", {
    class: "qty-input",
    type: "number",
    min: "0",
    value: String(line.quantity),
    "aria-label": "Quantity",
    onchange: async (e) => {
      const n = Math.max(0, Number(e.target.value) || 0);
      try {
        if (n === 0) await removeFromCart(line.id);
        else await updateCartItemQuantity(line.id, n);
        renderCartDrawer();
        refreshCart();
      } catch (err) {
        toast(err.message);
        renderCartDrawer();
      }
    },
  });

  return el(
    "div",
    { class: "cart-line" },
    line.image?.url && el("img", { class: "cart-line-img", src: line.image.url, alt: "" }),
    el(
      "div",
      { class: "cart-line-body" },
      el("p", { class: "cart-line-name" }, line.productName?.original || "Item"),
      details && el("p", { class: "cart-line-detail" }, details),
      el("p", { class: "cart-line-price" }, line.price?.formattedAmount || ""),
      el(
        "div",
        { class: "cart-line-actions" },
        qty,
        el(
          "button",
          {
            class: "link-btn",
            onclick: async () => {
              try {
                await removeFromCart(line.id);
                renderCartDrawer();
                refreshCart();
              } catch (err) {
                toast(err.message);
              }
            },
          },
          "Remove",
        ),
      ),
    ),
  );
}

/* ------------------------------------------------------------- list view */

function productCard(product) {
  const img = product.media?.main?.image;
  const price = product.actualPriceRange?.minValue?.formattedAmount || "";
  const compareAt = product.compareAtPriceRange?.minValue?.formattedAmount;
  const soldOut = product.inventory?.availabilityStatus === "OUT_OF_STOCK";
  return el(
    "a",
    { class: "card", href: `#/shop/p/${encodeURIComponent(product.slug)}` },
    el(
      "div",
      { class: "card-media" },
      img?.url ? el("img", { src: img.url, alt: img.altText || product.name, loading: "lazy" }) : el("div", { class: "card-media-fallback" }, initials(product.name)),
      soldOut && el("span", { class: "badge badge-soldout" }, "Sold out"),
    ),
    el("div", { class: "card-body" }, el("h3", { class: "card-title" }, product.name), el("p", { class: "card-price" }, compareAt && compareAt !== price ? [el("s", {}, compareAt), " ", price] : price)),
  );
}

function initials(name = "") {
  return name
    .split(/\s+/)
    .slice(0, 2)
    .map((w) => w[0] || "")
    .join("")
    .toUpperCase();
}

export async function renderShop(container, { categorySlug } = {}) {
  mount(
    container,
    sectionHead("Shop", "The full collection, straight from the studio."),
    skeletonGrid(8),
  );

  try {
    const [{ categories }, first] = await Promise.all([
      queryCategories().catch(() => ({ categories: [] })),
      queryProducts({ limit: 24 }),
    ]);
    const menu = categories.filter((c) => c.slug !== "all-products");
    let activeCategory = categorySlug ? menu.find((c) => c.slug === categorySlug) : null;

    let products = first.products;
    let nextCursor = first.nextCursor;
    if (activeCategory) {
      const res = await queryProductsByCategory(activeCategory.id, { limit: 24 });
      products = res.products;
      nextCursor = res.nextCursor;
    }

    if (!products.length && !activeCategory) {
      mount(
        container,
        sectionHead("Shop", ""),
        emptyState({
          title: "No products yet",
          copy: "Products added in the Wix dashboard appear here automatically.",
          linkHref: DASHBOARD.products,
          linkLabel: "Add products in Wix",
        }),
      );
      return;
    }

    const grid = el("div", { class: "card-grid" }, products.map(productCard));
    const more = el("div", { class: "load-more" });
    updateLoadMore();

    function updateLoadMore() {
      mount(
        more,
        nextCursor &&
          el(
            "button",
            {
              class: "btn btn-ghost",
              onclick: async (e) => {
                e.currentTarget.disabled = true;
                try {
                  const res = activeCategory
                    ? await queryProductsByCategory(activeCategory.id, { limit: 24, cursor: nextCursor })
                    : await queryProducts({ limit: 24, cursor: nextCursor });
                  nextCursor = res.nextCursor;
                  for (const p of res.products) grid.appendChild(productCard(p));
                } catch (err) {
                  toast(err.message);
                } finally {
                  updateLoadMore();
                }
              },
            },
            "Load more",
          ),
      );
    }

    const filters =
      menu.length &&
      el(
        "nav",
        { class: "chip-row", "aria-label": "Categories" },
        el("a", { class: `chip${!activeCategory ? " chip-active" : ""}`, href: "#/shop" }, "All"),
        menu.map((c) => el("a", { class: `chip${activeCategory?.id === c.id ? " chip-active" : ""}`, href: `#/shop/c/${encodeURIComponent(c.slug)}` }, c.name)),
      );

    mount(
      container,
      sectionHead("Shop", activeCategory ? activeCategory.name : "The full collection, straight from the studio."),
      filters,
      products.length ? grid : emptyState({ title: "Nothing in this category yet", copy: "Try another category.", linkHref: null }),
      more,
    );
  } catch (err) {
    mount(container, sectionHead("Shop", ""), errorPanel(err.message));
  }
}

/* ----------------------------------------------------------- detail view */

export async function renderProduct(container, slug) {
  mount(container, el("div", { class: "detail-loading" }, skeleton("media"), skeleton("line"), skeleton("line-short")));

  let product;
  try {
    product = await getProductBySlug(slug);
  } catch (err) {
    mount(container, errorPanel(err.message));
    return;
  }
  if (!product) {
    mount(container, emptyState({ title: "Product not found", copy: "It may have been removed or renamed.", linkHref: "#/shop", linkLabel: "Back to the shop" }));
    return;
  }

  const state = { optionChoices: {}, modifierChoices: {}, customText: {}, quantity: 1 };
  const variants = product.variantsInfo?.variants ?? [];
  const options = product.options ?? [];
  const modifiers = product.modifiers ?? [];

  function resolveVariant() {
    if (!options.length) return null;
    const chosen = Object.entries(state.optionChoices);
    if (chosen.length < options.length) return undefined; // incomplete selection
    return (
      variants.find((v) =>
        (v.choices ?? []).every((c) => state.optionChoices[c.optionChoiceIds?.optionId] === c.optionChoiceIds?.choiceId),
      ) || null
    );
  }

  function requirementsMet() {
    if (options.length) {
      const v = resolveVariant();
      if (!v || v.inventoryStatus?.inStock === false) return false;
    } else if (product.inventory?.availabilityStatus === "OUT_OF_STOCK") {
      return false;
    }
    for (const mod of modifiers) {
      if (!mod.mandatory) continue;
      if (mod.modifierRenderType === "FREE_TEXT") {
        if (!state.customText[mod.freeTextSettings?.key]?.trim()) return false;
      } else if (!state.modifierChoices[mod.key]) {
        return false;
      }
    }
    return true;
  }

  const addBtn = el("button", { class: "btn btn-primary btn-block" }, "Add to cart");
  addBtn.addEventListener("click", async () => {
    const variant = resolveVariant();
    addBtn.disabled = true;
    addBtn.textContent = "Adding…";
    try {
      await addToCart(product.id, variant?.id, state.quantity, {
        modifierChoices: state.modifierChoices,
        customTextFields: state.customText,
      });
      await refreshCart();
      toast("Added to cart", { tone: "ok", timeout: 3000 });
      openCartDrawer();
    } catch (err) {
      toast(err.message);
    } finally {
      addBtn.textContent = "Add to cart";
      syncGate();
    }
  });

  const priceLine = el("p", { class: "detail-price" });

  function syncGate() {
    const variant = resolveVariant();
    const ok = requirementsMet();
    addBtn.disabled = !ok;
    if (options.length && variant && variant.inventoryStatus?.inStock === false) {
      addBtn.textContent = "Out of stock";
    } else if (!options.length && product.inventory?.availabilityStatus === "OUT_OF_STOCK") {
      addBtn.textContent = "Out of stock";
    } else if (addBtn.textContent !== "Adding…") {
      addBtn.textContent = "Add to cart";
    }
    const money = variant?.price?.actualPrice
      ? formatMoney(variant.price.actualPrice)
      : product.actualPriceRange?.minValue?.formattedAmount || "";
    priceLine.textContent = money;
  }

  const optionControls = options.map((opt) => {
    const choices = opt.choicesSettings?.choices ?? [];
    const row = el("div", { class: "choice-row", role: "group", "aria-label": opt.name });
    for (const choice of choices) {
      if (choice.visible === false) continue;
      const btn = el(
        "button",
        {
          class: `choice${choice.inStock === false ? " choice-out" : ""}`,
          type: "button",
          onclick: () => {
            state.optionChoices[opt.id] = choice.choiceId;
            for (const sib of row.children) sib.classList.remove("choice-active");
            btn.classList.add("choice-active");
            syncGate();
          },
        },
        choice.name,
      );
      row.appendChild(btn);
    }
    return el("div", { class: "field" }, el("label", { class: "field-label" }, opt.name), row);
  });

  const modifierControls = modifiers.map((mod) => {
    const label = el("label", { class: "field-label" }, mod.name, mod.mandatory ? "" : el("span", { class: "field-hint" }, " (optional)"));
    if (mod.modifierRenderType === "FREE_TEXT") {
      const input = el("input", {
        class: "text-input",
        type: "text",
        maxLength: mod.freeTextSettings?.maxCharCount || 200,
        oninput: (e) => {
          state.customText[mod.freeTextSettings?.key] = e.target.value;
          syncGate();
        },
      });
      return el("div", { class: "field" }, label, input);
    }
    const row = el("div", { class: "choice-row", role: "group", "aria-label": mod.name });
    for (const choice of mod.choicesSettings?.choices ?? []) {
      const btn = el(
        "button",
        {
          class: "choice",
          type: "button",
          onclick: () => {
            state.modifierChoices[mod.key] = choice.key;
            for (const sib of row.children) sib.classList.remove("choice-active");
            btn.classList.add("choice-active");
            syncGate();
          },
        },
        choice.name,
      );
      row.appendChild(btn);
    }
    return el("div", { class: "field" }, label, row);
  });

  const qtyField = el(
    "div",
    { class: "field field-qty" },
    el("label", { class: "field-label", for: "pdp-qty" }, "Quantity"),
    el("input", {
      id: "pdp-qty",
      class: "qty-input",
      type: "number",
      min: "1",
      value: "1",
      onchange: (e) => {
        state.quantity = Math.max(1, Number(e.target.value) || 1);
      },
    }),
  );

  const gallery = (product.media?.itemsInfo?.items ?? []).map((m) => m.image).filter((i) => i?.url);
  const mainImg = product.media?.main?.image;
  const heroSrc = mainImg?.url || gallery[0]?.url;
  const mediaCol = el(
    "div",
    { class: "detail-media" },
    heroSrc ? el("img", { id: "pdp-hero", src: heroSrc, alt: mainImg?.altText || product.name }) : el("div", { class: "card-media-fallback detail-fallback" }, initials(product.name)),
    gallery.length > 1 &&
      el(
        "div",
        { class: "thumb-row" },
        gallery.map((img) =>
          el(
            "button",
            { class: "thumb", type: "button", onclick: () => (document.getElementById("pdp-hero").src = img.url) },
            el("img", { src: img.url, alt: img.altText || "" }),
          ),
        ),
      ),
  );

  const description = el("div", { class: "rich-content detail-description" });
  // plainDescription is HTML despite the name — render it, don't show raw tags.
  if (product.plainDescription) description.innerHTML = product.plainDescription;

  mount(
    container,
    el("a", { class: "back-link", href: "#/shop" }, "← Shop"),
    el(
      "article",
      { class: "detail-grid" },
      mediaCol,
      el(
        "div",
        { class: "detail-body" },
        el("h1", { class: "detail-title" }, product.name),
        priceLine,
        optionControls,
        modifierControls,
        qtyField,
        addBtn,
        description,
      ),
    ),
  );
  syncGate();
}

function sectionHead(title, sub) {
  return el("header", { class: "section-head" }, el("h1", { class: "section-title" }, title), sub && el("p", { class: "section-sub" }, sub));
}
