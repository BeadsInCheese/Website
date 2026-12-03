// Games / Software / Blog listing views: category chips, search box, card grid.
// Filter state is keyed by section name ("games", "software", "blog").

import { SECTIONS } from "../config.js";
import { itemsOfType, state } from "../state.js";
import { $, clear, el } from "../utils/dom.js";
import { byDateDesc } from "../utils/format.js";
import { createCard } from "../ui/cards.js";

function matches(item, filter) {
  if (filter.category !== "all" && item.category !== filter.category) return false;
  const q = filter.search.trim().toLowerCase();
  if (!q) return true;
  const haystack = [item.title, item.description, item.category, ...(item.tags || [])].join(" ").toLowerCase();
  return haystack.includes(q);
}

export function renderSection(key) {
  const { type, prefix } = SECTIONS[key];
  const filter = state.filters[key];

  let items = itemsOfType(type);
  if (type === "blog") items = [...items].sort(byDateDesc);

  const categories = ["all", ...new Set(items.map((i) => i.category).filter(Boolean))];
  if (!categories.includes(filter.category)) filter.category = "all";

  const filters = $(`${prefix}-filters`);
  clear(filters);
  filters.append(
    ...categories.map((cat) =>
      el("button", {
        type: "button",
        class: `chip${filter.category === cat ? " active" : ""}`,
        text: cat === "all" ? "All" : cat,
        "aria-pressed": String(filter.category === cat),
        on: {
          click: () => {
            filter.category = cat;
            renderSection(key);
          },
        },
      })
    )
  );

  const shown = items.filter((item) => matches(item, filter));
  const grid = $(`${prefix}-grid`);
  clear(grid);
  grid.append(...shown.map(createCard));
  $(`${prefix}-empty`).hidden = shown.length > 0;
}

export function renderAllSections() {
  Object.keys(SECTIONS).forEach(renderSection);
}

export function bindSearch() {
  for (const [key, { prefix }] of Object.entries(SECTIONS)) {
    $(`${prefix}-search`).addEventListener("input", (e) => {
      state.filters[key].search = e.target.value;
      renderSection(key);
    });
  }
}
