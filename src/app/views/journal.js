/**
 * Journal (Wix Blog): post feed with category filter, and post pages rendered
 * from richContent (with a contentText fallback). Cover images come from
 * post.media.wixMedia.image.url only — no stock placeholders, ever.
 */

import { queryPosts, getPostBySlug, queryPostsByCategory, queryCategories, queryTags } from "../../rest/wix-blog.js";
import { renderRicos, renderPlainText } from "../ricos.js";
import { el, mount, formatDate, skeletonGrid, skeleton, toast, emptyState, errorPanel } from "../dom.js";
import { DASHBOARD } from "../config.js";

function firstRichImage(post) {
  for (const node of post.richContent?.nodes ?? []) {
    if (node.type === "IMAGE" && node.imageData?.image?.src?.url) return node.imageData.image.src.url;
  }
  return null;
}

function postCard(post, { large = false } = {}) {
  const cover = post.media?.wixMedia?.image?.url || firstRichImage(post);
  return el(
    "a",
    { class: `card post-card${large ? " post-card-large" : ""}`, href: `#/journal/${encodeURIComponent(post.slug)}` },
    cover && el("div", { class: "card-media" }, el("img", { src: cover, alt: post.title, loading: "lazy" })),
    el(
      "div",
      { class: "card-body" },
      el("p", { class: "card-meta" }, formatDate(post.firstPublishedDate), post.minutesToRead ? ` · ${post.minutesToRead} min read` : ""),
      el("h3", { class: "card-title" }, post.title),
      post.excerpt && el("p", { class: "card-sub" }, post.excerpt),
    ),
  );
}

export async function renderJournal(container, { categorySlug } = {}) {
  mount(container, sectionHead("Journal", "Notes, news, and longer reads."), skeletonGrid(6));
  try {
    const { categories } = await queryCategories().catch(() => ({ categories: [] }));
    const menu = categories.filter((c) => (c.postCount ?? 1) > 0);
    const activeCategory = categorySlug ? menu.find((c) => c.slug === categorySlug) : null;

    const res = activeCategory ? await queryPostsByCategory(activeCategory.id, { limit: 24 }) : await queryPosts({ limit: 24 });
    let { posts, nextCursor } = res;

    if (!posts.length && !activeCategory) {
      mount(
        container,
        sectionHead("Journal", ""),
        emptyState({
          title: "No posts yet",
          copy: "Posts published in the Wix dashboard appear here automatically.",
          linkHref: DASHBOARD.blogPosts,
          linkLabel: "Write a post in Wix",
        }),
      );
      return;
    }

    const grid = el("div", { class: "card-grid post-grid" }, posts.map((p) => postCard(p)));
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
                  const next = activeCategory
                    ? await queryPostsByCategory(activeCategory.id, { limit: 24, cursor: nextCursor })
                    : await queryPosts({ limit: 24, cursor: nextCursor });
                  nextCursor = next.nextCursor;
                  for (const p of next.posts) grid.appendChild(postCard(p));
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
        { class: "chip-row", "aria-label": "Blog categories" },
        el("a", { class: `chip${!activeCategory ? " chip-active" : ""}`, href: "#/journal" }, "All"),
        menu.map((c) => el("a", { class: `chip${activeCategory?.id === c.id ? " chip-active" : ""}`, href: `#/journal/c/${encodeURIComponent(c.slug)}` }, c.label)),
      );

    mount(
      container,
      sectionHead("Journal", activeCategory ? activeCategory.label : "Notes, news, and longer reads."),
      filters,
      posts.length ? grid : emptyState({ title: "Nothing here yet", copy: "Try another category.", linkHref: null }),
      more,
    );
  } catch (err) {
    mount(container, sectionHead("Journal", ""), errorPanel(err.message));
  }
}

export async function renderPost(container, slug) {
  mount(container, el("div", { class: "detail-loading" }, skeleton("line"), skeleton("media"), skeleton("line"), skeleton("line-short")));

  const post = await getPostBySlug(slug);
  if (!post) {
    mount(container, emptyState({ title: "Post not found", copy: "It may have been unpublished or renamed.", linkHref: "#/journal", linkLabel: "Back to the journal" }));
    return;
  }

  let labels = [];
  try {
    const [{ categories }, { tags }] = await Promise.all([
      (post.categoryIds ?? []).length ? queryCategories() : { categories: [] },
      (post.tagIds ?? []).length ? queryTags() : { tags: [] },
    ]);
    const catById = new Map(categories.map((c) => [c.id, c.label]));
    const tagById = new Map(tags.map((t) => [t.id, t.label]));
    labels = [
      ...(post.categoryIds ?? []).map((id) => catById.get(id)).filter(Boolean),
      ...(post.tagIds ?? []).map((id) => tagById.get(id)).filter(Boolean),
    ];
  } catch {
    /* chips are decorative — skip on failure */
  }

  const cover = post.media?.wixMedia?.image?.url;
  const body = renderRicos(post.richContent) || renderPlainText(post.contentText);

  mount(
    container,
    el("a", { class: "back-link", href: "#/journal" }, "← Journal"),
    el(
      "article",
      { class: "post-article" },
      el("p", { class: "card-meta" }, formatDate(post.firstPublishedDate), post.minutesToRead ? ` · ${post.minutesToRead} min read` : ""),
      el("h1", { class: "post-title" }, post.title),
      labels.length && el("div", { class: "chip-row chip-row-static" }, labels.map((l) => el("span", { class: "chip chip-passive" }, l))),
      cover && el("img", { class: "post-cover", src: cover, alt: post.title }),
      body || el("p", { class: "empty-copy" }, "This post has no content."),
    ),
  );
}

function sectionHead(title, sub) {
  return el("header", { class: "section-head" }, el("h1", { class: "section-title" }, title), sub && el("p", { class: "section-sub" }, sub));
}
