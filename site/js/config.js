// Central constants: change tabs, sections or storage keys here.

export const THEME_KEY = "aarnituli_theme";
export const CATALOG_URL = "projects.json";
export const POSTS_DIR = "posts";

export const DEFAULT_TAB = "home";
export const TABS = ["home", "games", "software", "blog", "about"];

export const DEFAULT_SITE_NAME = "aarnituli";
export const DEFAULT_TAGLINE =
  "Games on itch.io, standalone software utilities, and personal experiments.";

// Catalog-backed sections, keyed by tab. `prefix` matches the element ids in
// index.html (`<prefix>-grid`, `<prefix>-filters`, `<prefix>-search`, `<prefix>-empty`).
export const SECTIONS = {
  games: { type: "game", prefix: "games" },
  software: { type: "software", prefix: "software" },
  blog: { type: "blog", prefix: "blog" },
};

// Per item type: pill style, fallback label, embed stage prefix (if embeddable).
export const TYPE_META = {
  game: { pill: "pill-game", fallback: "Game", embedPrefix: "games", tab: "games" },
  software: { pill: "pill-software", fallback: "Software", embedPrefix: "software", tab: "software" },
  blog: { pill: "pill-blog", fallback: "Post", tab: "blog" },
};
