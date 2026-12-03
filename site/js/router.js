// Tiny hash router: #home, #games, #software, #about, #blog and #blog/<post-id>.

import { DEFAULT_TAB, TABS } from "./config.js";

let handler = () => {};

export function parseRoute() {
  const [rawTab = "", rawArg] = window.location.hash.replace(/^#/, "").split("/");
  const tab = rawTab.toLowerCase();
  let arg = null;
  if (rawArg) {
    try {
      arg = decodeURIComponent(rawArg);
    } catch {
      arg = rawArg;
    }
  }
  return { tab: TABS.includes(tab) ? tab : DEFAULT_TAB, arg };
}

export function startRouter(onRoute) {
  handler = onRoute;
  // Anchors and back/forward navigation both end up as hashchange.
  window.addEventListener("hashchange", () => {
    handler(parseRoute());
    window.scrollTo({ top: 0 });
  });
  handler(parseRoute());
}

/** Programmatic navigation: updates the URL and renders synchronously. */
export function goto(hash) {
  if (window.location.hash !== hash) history.pushState(null, "", hash);
  handler(parseRoute());
}

/** Re-run the current route (e.g. after the catalog finished loading). */
export function refreshRoute() {
  handler(parseRoute());
}

export const postHash = (id) => `#blog/${encodeURIComponent(id)}`;
