// Entry point: wires modules together. No rendering logic lives here.

import { SECTIONS } from "./config.js";
import { startRouter, refreshRoute } from "./router.js";
import { fetchCatalog } from "./services/catalog.js";
import { setCatalog } from "./state.js";
import { bindEmbedStage } from "./ui/embed.js";
import { initNav, showTab } from "./ui/nav.js";
import { initTheme } from "./ui/theme.js";
import { $, clear, el } from "./utils/dom.js";
import { showBlogList, showPost } from "./views/blog.js";
import { renderHome } from "./views/home.js";
import { bindSearch, renderAllSections } from "./views/section.js";
import { renderSite } from "./views/site.js";

function onRoute({ tab, arg }) {
  showTab(tab);
  if (tab !== "blog") return;
  if (arg) showPost(arg);
  else showBlogList();
}

function renderAll() {
  renderSite();
  renderHome();
  renderAllSections();
}

function showCatalogError() {
  const banner = $("catalog-banner");
  clear(banner);
  banner.append(
    "Could not fetch ",
    el("code", { text: "projects.json" }),
    ". Make sure the site is served over HTTP (for example ",
    el("code", { text: "python server.py" }),
    ")."
  );
  banner.hidden = false;
}

async function loadCatalog() {
  $("catalog-banner").hidden = true;
  try {
    setCatalog(await fetchCatalog());
  } catch {
    showCatalogError();
  }
  renderAll();
  refreshRoute(); // a deep link like #blog/my-post needs the catalog first
}

initTheme();
initNav();
bindSearch();
Object.values(SECTIONS).forEach(({ prefix }) => {
  if ($(`${prefix}-embed-stage`)) bindEmbedStage(prefix);
});
startRouter(onRoute);
loadCatalog();
