// Single source of truth for the loaded catalog and per-section filters.

import { SECTIONS } from "./config.js";

export const state = {
  catalog: { site: {}, items: [] },
  loaded: false,
  filters: Object.fromEntries(
    Object.keys(SECTIONS).map((key) => [key, { category: "all", search: "" }])
  ),
};

export function setCatalog(raw) {
  const data = raw && typeof raw === "object" ? raw : {};
  state.catalog = {
    site: data.site && typeof data.site === "object" ? data.site : {},
    items: Array.isArray(data.items) ? data.items : [],
  };
  state.loaded = true;
}

export const siteInfo = () => state.catalog.site;
export const itemsOfType = (type) => state.catalog.items.filter((i) => i.type === type);
export const findItem = (type, id) => state.catalog.items.find((i) => i.type === type && i.id === id);
