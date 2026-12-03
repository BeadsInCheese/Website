// Network access: the JSON catalog and markdown blog posts.

import { CATALOG_URL, POSTS_DIR } from "../config.js";
import { isSafeUrl } from "../utils/url.js";

export async function fetchCatalog() {
  const res = await fetch(CATALOG_URL, { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

/** Where a post's markdown lives: explicit `postUrl`, else posts/<id>.md */
export function postPath(item) {
  if (isSafeUrl(item.postUrl)) return item.postUrl;
  return `${POSTS_DIR}/${encodeURIComponent(item.id)}.md`;
}

const postCache = new Map();

export async function fetchPost(item) {
  const path = postPath(item);
  if (postCache.has(path)) return postCache.get(path);
  const res = await fetch(path, { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const text = await res.text();
  postCache.set(path, text);
  return text;
}
