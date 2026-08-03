/** Tiny DOM + formatting helpers shared by every view. No framework, no deps. */

/**
 * Create an element. `attrs` maps to properties/attributes; `children` may be
 * nodes, strings, arrays, or null/undefined (skipped).
 */
export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value == null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key === "html") node.innerHTML = value;
    else if (key === "dataset") Object.assign(node.dataset, value);
    else if (key.startsWith("on") && typeof value === "function") node.addEventListener(key.slice(2), value);
    else if (key in node && key !== "list" && key !== "form") node[key] = value;
    else node.setAttribute(key, value);
  }
  append(node, children);
  return node;
}

function append(node, child) {
  if (child == null || child === false) return;
  if (Array.isArray(child)) {
    for (const c of child) append(node, c);
  } else if (child instanceof Node) {
    node.appendChild(child);
  } else {
    node.appendChild(document.createTextNode(String(child)));
  }
}

/** Replace a container's content. */
export function mount(container, ...children) {
  container.replaceChildren();
  append(container, children);
}

/**
 * Format a Wix money object `{ value, currency, formattedValue? }`.
 * Prefers formattedValue; builds from value+currency when absent.
 */
export function formatMoney(money) {
  if (!money) return "";
  if (money.formattedValue) return money.formattedValue;
  if (money.formattedAmount) return money.formattedAmount;
  const value = money.value ?? money.amount;
  if (value == null) return "";
  const currency = money.currency;
  try {
    if (currency) {
      return new Intl.NumberFormat(undefined, { style: "currency", currency }).format(Number(value));
    }
  } catch {
    /* unknown currency code — fall through */
  }
  return currency ? `${value} ${currency}` : String(value);
}

/** Format an ISO date as a readable date line. */
export function formatDate(iso, opts = { year: "numeric", month: "long", day: "numeric" }) {
  if (!iso) return "";
  try {
    return new Intl.DateTimeFormat(undefined, opts).format(new Date(iso));
  } catch {
    return iso;
  }
}

/** Format a local wall-clock string ("YYYY-MM-DDThh:mm:ss") as a time. */
export function formatLocalTime(local) {
  if (!local) return "";
  const [, time = ""] = local.split("T");
  const [h, m] = time.split(":");
  if (h == null) return local;
  const d = new Date();
  d.setHours(Number(h), Number(m || 0));
  try {
    return new Intl.DateTimeFormat(undefined, { hour: "numeric", minute: "2-digit" }).format(d);
  } catch {
    return `${h}:${m}`;
  }
}

/** Loading skeleton block. */
export function skeleton(kind = "block") {
  return el("div", { class: `skeleton skeleton-${kind}`, "aria-hidden": "true" });
}

/** Grid of card skeletons for list views. */
export function skeletonGrid(n = 6) {
  const grid = el("div", { class: "card-grid" });
  for (let i = 0; i < n; i++) {
    grid.appendChild(
      el("div", { class: "card card-skeleton" }, skeleton("media"), skeleton("line"), skeleton("line-short")),
    );
  }
  return grid;
}

/** Non-blocking toast for surfaced errors and confirmations. */
export function toast(message, { tone = "error", timeout = 6000 } = {}) {
  let host = document.getElementById("toasts");
  if (!host) {
    host = el("div", { id: "toasts" });
    document.body.appendChild(host);
  }
  const item = el("div", { class: `toast toast-${tone}`, role: "status" }, message);
  host.appendChild(item);
  requestAnimationFrame(() => item.classList.add("toast-in"));
  setTimeout(() => {
    item.classList.remove("toast-in");
    setTimeout(() => item.remove(), 350);
  }, timeout);
}

/** Standardised error panel for a section that failed to load. */
export function errorPanel(message) {
  return el(
    "div",
    { class: "empty-state" },
    el("p", { class: "empty-title" }, "Something went wrong"),
    el("p", { class: "empty-copy" }, message),
  );
}

/**
 * Owner-facing empty state: the app is installed but has no content yet.
 * Links to the Wix dashboard page where content is added.
 */
export function emptyState({ title, copy, linkHref, linkLabel }) {
  return el(
    "div",
    { class: "empty-state" },
    el("p", { class: "empty-title" }, title),
    el("p", { class: "empty-copy" }, copy),
    linkHref && el("a", { class: "empty-link", href: linkHref, target: "_blank", rel: "noopener" }, linkLabel || "Open the Wix dashboard"),
  );
}
