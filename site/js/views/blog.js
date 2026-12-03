// Blog view: switches between the post list and a single rendered post.

import { fetchPost } from "../services/catalog.js";
import { findItem, state } from "../state.js";
import { $, clear, el } from "../utils/dom.js";
import { formatDate, readingTime } from "../utils/format.js";
import { renderMarkdown } from "../utils/markdown.js";
import { baseTitle } from "./site.js";

let requestId = 0; // guards against out-of-order responses when navigating quickly

export function showBlogList() {
  requestId++;
  $("blog-list").hidden = false;
  $("blog-post").hidden = true;
  document.title = baseTitle();
}

function setBody(...nodes) {
  const body = $("blog-post-body");
  clear(body);
  body.append(...nodes);
}

function fillHeader(item, extraMeta) {
  const meta = $("blog-post-meta");
  clear(meta);
  meta.append(
    el("span", { class: "pill pill-blog", text: item.category || "Post" }),
    item.date ? el("span", { class: "muted mono", text: formatDate(item.date) }) : null,
    extraMeta ? el("span", { class: "muted mono", text: extraMeta }) : null
  );
  $("blog-post-title").textContent = item.title || "Untitled";
  const tags = $("blog-post-tags");
  clear(tags);
  tags.append(...(item.tags || []).map((t) => el("span", { class: "tag-badge", text: t })));
}

export async function showPost(id) {
  const mine = ++requestId;
  $("blog-list").hidden = true;
  $("blog-post").hidden = false;

  const item = findItem("blog", id);
  if (!item) {
    // Catalog may still be loading; main.js re-runs the route once it arrives.
    fillHeader({ title: state.loaded ? "Post not found" : "Loading…" });
    setBody(
      el("p", { class: "post-state", text: state.loaded ? "That post doesn't exist (or was removed)." : "Loading post…" })
    );
    return;
  }

  fillHeader(item);
  document.title = `${item.title} — ${baseTitle()}`;
  setBody(el("p", { class: "post-state", text: "Loading post…" }));

  try {
    const markdown = await fetchPost(item);
    if (mine !== requestId) return;
    fillHeader(item, readingTime(markdown));
    setBody(renderMarkdown(markdown));
  } catch {
    if (mine !== requestId) return;
    setBody(
      el("p", { class: "post-state" }, "Couldn't load this post. Expected a markdown file at ", el("code", { text: `posts/${item.id}.md` }), ".")
    );
  }
}
