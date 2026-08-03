/**
 * Minimal Ricos rich-content renderer.
 *
 * Wix returns long-form bodies (blog posts, event descriptions) as a Ricos
 * document — `{ nodes: [...] }`, not a string. This renders the common node
 * types to DOM without any dependency; unknown node types degrade to their
 * text content rather than crashing. For short teasers use the API's plain
 * fields (excerpt / shortDescription / contentText) instead.
 */

import { el } from "./dom.js";

function renderTextNode(node) {
  const data = node.textData || {};
  let out = document.createTextNode(data.text || "");
  for (const dec of data.decorations || []) {
    const wrap = (tag, attrs = {}) => {
      const w = el(tag, attrs);
      w.appendChild(out);
      out = w;
    };
    switch (dec.type) {
      case "BOLD":
        wrap("strong");
        break;
      case "ITALIC":
        wrap("em");
        break;
      case "UNDERLINE":
        wrap("u");
        break;
      case "LINK": {
        const url = dec.linkData?.link?.url;
        if (url) wrap("a", { href: url, target: "_blank", rel: "noopener" });
        break;
      }
      default:
        break;
    }
  }
  return out;
}

function renderChildren(node) {
  return (node.nodes || []).map(renderNode).filter(Boolean);
}

function renderNode(node) {
  switch (node.type) {
    case "PARAGRAPH":
      return el("p", {}, renderChildren(node));
    case "TEXT":
      return renderTextNode(node);
    case "HEADING": {
      const level = Math.min(Math.max(node.headingData?.level || 2, 2), 4);
      return el(`h${level}`, {}, renderChildren(node));
    }
    case "BLOCKQUOTE":
      return el("blockquote", {}, renderChildren(node));
    case "BULLETED_LIST":
      return el("ul", {}, renderChildren(node));
    case "ORDERED_LIST":
      return el("ol", {}, renderChildren(node));
    case "LIST_ITEM":
      return el("li", {}, renderChildren(node));
    case "DIVIDER":
      return el("hr");
    case "IMAGE": {
      const src = node.imageData?.image?.src;
      const url = src?.url || (src?.id ? `https://static.wixstatic.com/media/${src.id}` : null);
      if (!url) return null;
      return el("figure", { class: "rich-figure" }, el("img", { src: url, alt: node.imageData?.altText || "", loading: "lazy" }));
    }
    default: {
      const children = renderChildren(node);
      return children.length ? el("div", {}, children) : null;
    }
  }
}

/**
 * Render a Ricos document to a DOM element.
 * @param {{ nodes?: object[] }|null} doc
 * @returns {HTMLElement|null} null when the document is empty/absent.
 */
export function renderRicos(doc) {
  if (!doc || !Array.isArray(doc.nodes) || !doc.nodes.length) return null;
  const out = el("div", { class: "rich-content" });
  for (const node of doc.nodes) {
    const rendered = renderNode(node);
    if (rendered) out.appendChild(rendered);
  }
  return out.childNodes.length ? out : null;
}

/** Fallback: render plain text (split on newlines) as paragraphs. */
export function renderPlainText(text) {
  if (!text) return null;
  const out = el("div", { class: "rich-content" });
  for (const para of String(text).split(/\n+/)) {
    if (para.trim()) out.appendChild(el("p", {}, para.trim()));
  }
  return out.childNodes.length ? out : null;
}
