// Home view: stats strip and featured items.

import { state } from "../state.js";
import { $, clear } from "../utils/dom.js";
import { isSafeUrl } from "../utils/url.js";
import { createCard } from "../ui/cards.js";

export function renderHome() {
  const items = state.catalog.items;
  const count = (type) => items.filter((i) => i.type === type).length;

  $("stat-games").textContent = String(count("game"));
  $("stat-software").textContent = String(count("software"));
  $("stat-blog").textContent = String(count("blog"));
  $("stat-embeddable").textContent = String(items.filter((i) => isSafeUrl(i.embedUrl)).length);

  const featured = items.filter((i) => i.featured);
  const grid = $("featured-grid");
  clear(grid);
  grid.append(...featured.map(createCard));
  $("featured-empty").hidden = featured.length > 0;
}
