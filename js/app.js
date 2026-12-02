/* =========================================================
   aarnituli — Data-Driven Homepage (JSON Catalog + Embeds)
   ========================================================= */

(function () {
  "use strict";

  const VALID_TABS = ["home", "games", "software", "about","blog"];
  const THEME_KEY = "aarnituli_theme";

  let catalog = { site: {}, items: [] };

  const filterState = {
    game: { category: "all", search: "" },
    software: { category: "all", search: "" },
    blog: { category: "all", search: "" }
  };

  const navLinksWrap = document.getElementById("nav-links");
  const navToggle = document.getElementById("nav-toggle");
  const themeToggle = document.getElementById("theme-toggle");
  const themeIcon = document.getElementById("theme-icon");
  const bannerEl = document.getElementById("catalog-banner");

  function isSafeUrl(raw, allowMailto = false) {
    if (!raw || typeof raw !== "string") return false;
    const trimmed = raw.trim();
    if (!trimmed) return false;
    if (/^(https?:\/\/|\/|\.\/|\.\.\/)/i.test(trimmed)) return true;
    if (allowMailto && /^mailto:/i.test(trimmed)) return true;
    return !/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(trimmed);
  }

  function isItchWidgetUrl(url) {
    return /^https?:\/\/(?:www\.)?itch\.io\/embed\/\d+/i.test(url || "");
  }

  function setActiveTab(tabName, updateHash = true) {
    const target = VALID_TABS.includes(tabName) ? tabName : "home";

    VALID_TABS.forEach((tab) => {
      const view = document.getElementById(`view-${tab}`);
      const link = document.querySelector(`.nav-link[data-tab="${tab}"]`);
      const isCurrent = tab === target;

      if (view) {
        view.hidden = !isCurrent;
      }
      if (link) {
        link.classList.toggle("active", isCurrent);
        link.setAttribute("aria-selected", String(isCurrent));
      }
    });

    if (updateHash && window.location.hash !== `#${target}`) {
      history.pushState(null, "", `#${target}`);
    }

    navLinksWrap.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
  }

  function applyTheme(theme) {
    const resolved = theme === "light" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", resolved);
    localStorage.setItem(THEME_KEY, resolved);
    themeIcon.innerHTML = resolved === "light" ? "&#9790;" : "&#9788;";
    themeToggle.setAttribute(
      "aria-label",
      resolved === "light" ? "Switch to dark theme" : "Switch to light theme"
    );
  }

  function renderSiteMeta() {
    const site = catalog.site || {};
    const name = site.name || "aarnituli";

    document.getElementById("site-brand-name").textContent = name;
    document.getElementById("footer-brand").textContent = name;
    document.title = `${name} — Home, Games, Misc Software & About`;

    const heroTitle = document.getElementById("hero-title");
    heroTitle.textContent = "Welcome to ";
    const accent = document.createElement("span");
    accent.className = "accent-text";
    accent.textContent = name;
    heroTitle.appendChild(accent);

    document.getElementById("hero-tagline").textContent =
      site.tagline || "Games on itch.io, standalone software utilities, and personal experiments.";

    document.getElementById("about-title").textContent = site.aboutTitle || `About ${name}`;

    const paragraphsWrap = document.getElementById("about-paragraphs");
    paragraphsWrap.innerHTML = "";
    (Array.isArray(site.aboutParagraphs) ? site.aboutParagraphs : []).forEach((text) => {
      const p = document.createElement("p");
      p.textContent = text;
      paragraphsWrap.appendChild(p);
    });

    const skillsWrap = document.getElementById("about-skills");
    skillsWrap.innerHTML = "";
    (Array.isArray(site.skills) ? site.skills : []).forEach((skill) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = skill;
      skillsWrap.appendChild(chip);
    });

    const linksWrap = document.getElementById("about-links");
    linksWrap.innerHTML = "";
    (Array.isArray(site.links) ? site.links : []).forEach((entry) => {
      if (!isSafeUrl(entry.url, true)) return;
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = entry.url;
      if (!/^mailto:/i.test(entry.url)) {
        a.target = "_blank";
        a.rel = "noopener noreferrer";
      }
      const label = document.createElement("span");
      label.textContent = entry.label || entry.url;
      const arrow = document.createElement("span");
      arrow.className = "muted";
      arrow.textContent = "↗";
      a.append(label, arrow);
      li.appendChild(a);
      linksWrap.appendChild(li);
    });
  }

  function renderStats() {
    const items = catalog.items || [];
    const gamesCount = items.filter((i) => i.type === "game").length;
    const softwareCount = items.filter((i) => i.type === "software").length;
    const embedCount = items.filter((i) => isSafeUrl(i.embedUrl)).length;

    document.getElementById("stat-games").textContent = String(gamesCount);
    document.getElementById("stat-software").textContent = String(softwareCount);
    document.getElementById("stat-embeddable").textContent = String(embedCount);
  }

  function openEmbed(item) {
    if (!isSafeUrl(item.embedUrl)) return;

    const isGame = item.type === "game";
    const tab = isGame ? "games" : "software";
    const prefix = isGame ? "games" : "software";

    setActiveTab(tab);

    const stage = document.getElementById(`${prefix}-embed-stage`);
    const titleEl = document.getElementById(`${prefix}-embed-title`);
    const popoutEl = document.getElementById(`${prefix}-embed-popout`);
    const frameEl = document.getElementById(`${prefix}-embed-frame`);
    const wrapEl = stage.querySelector(".embed-frame-wrap");

    wrapEl.classList.toggle("widget-mode", isItchWidgetUrl(item.embedUrl));
    titleEl.textContent = item.title;
    frameEl.src = item.embedUrl;

    popoutEl.href = isSafeUrl(item.url) ? item.url : item.embedUrl;

    stage.hidden = false;
    stage.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function createProjectCard(item) {
    const card = document.createElement("article");
    card.className = "feature-card card-surface";

    const top = document.createElement("div");
    top.className = "card-top";

    const pill = document.createElement("span");
    pill.className = item.type === "game" ? "pill pill-game" : "pill pill-software";
    pill.textContent = item.category || (item.type === "game" ? "Game" : "Software");

    const ver = document.createElement("span");
    ver.className = "muted mono";
    ver.textContent = item.version || "";

    top.append(pill, ver);

    const heading = document.createElement("h3");
    heading.textContent = item.title || "Untitled Project";

    const desc = document.createElement("p");
    desc.textContent = item.description || "";

    card.append(top, heading, desc);

    if (Array.isArray(item.tags) && item.tags.length > 0) {
      const tagRow = document.createElement("div");
      tagRow.className = "tag-row";
      item.tags.forEach((tag) => {
        const span = document.createElement("span");
        span.className = "tag-badge";
        span.textContent = tag;
        tagRow.appendChild(span);
      });
      card.appendChild(tagRow);
    }

    const actions = document.createElement("div");
    actions.className = "card-actions";

    if (isSafeUrl(item.embedUrl)) {
      const embedBtn = document.createElement("button");
      embedBtn.type = "button";
      embedBtn.className = "btn btn-primary btn-sm";
      embedBtn.textContent = item.type === "game" ? "Play Embedded" : "Open Embedded";
      embedBtn.addEventListener("click", () => openEmbed(item));
      actions.appendChild(embedBtn);
    }

    if (isSafeUrl(item.url)) {
      const link = document.createElement("a");
      link.className = isSafeUrl(item.embedUrl) ? "btn btn-secondary btn-sm" : "btn btn-primary btn-sm";
      link.href = item.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      if (item.type === "game" && /itch\.io/i.test(item.url)) {
        link.textContent = "View on itch.io";
      } else {
        link.textContent = item.type === "game" ? "Open Link" : "Launch Link";
      }
      actions.appendChild(link);
    }

    if (isSafeUrl(item.downloadUrl)) {
      const dl = document.createElement("a");
      dl.className = "btn btn-secondary btn-sm";
      dl.href = item.downloadUrl;
      dl.target = "_blank";
      dl.rel = "noopener noreferrer";
      dl.textContent = "Download";
      actions.appendChild(dl);
    }

    if (isSafeUrl(item.repoUrl)) {
      const repo = document.createElement("a");
      repo.className = "btn btn-ghost btn-sm";
      repo.href = item.repoUrl;
      repo.target = "_blank";
      repo.rel = "noopener noreferrer";
      repo.textContent = "Source";
      actions.appendChild(repo);
    }

    card.appendChild(actions);
    return card;
  }

  function renderFeatured() {
    const grid = document.getElementById("featured-grid");
    const empty = document.getElementById("featured-empty");
    const featured = (catalog.items || []).filter((i) => i.featured);

    grid.innerHTML = "";
    featured.forEach((item) => grid.appendChild(createProjectCard(item)));
    empty.hidden = featured.length > 0;
  }

  function renderCatalogSection(type) {
    const prefix = type
    const items = (catalog.items || []).filter((i) => i.type === type);
    let t=type;
    if (type==="games"){
        t="game";
    }
    const state = filterState[t];

    const filtersEl = document.getElementById(`${prefix}-filters`);
    const categories = ["all", ...new Set(items.map((i) => i.category).filter(Boolean))];
    console.log(JSON.stringify(filterState)+" : "+type);
    if (!categories.includes(state.category)) {
      state.category = "all";
    }

    filtersEl.innerHTML = "";
    categories.forEach((cat) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `chip${state.category === cat ? " active" : ""}`;
      btn.textContent = cat === "all" ? "All" : cat;
      btn.addEventListener("click", () => {
        state.category = cat;
        renderCatalogSection(type);
      });
      filtersEl.appendChild(btn);
    });

    const q = state.search.trim().toLowerCase();
    const filtered = items.filter((item) => {
      const catOk = state.category === "all" || item.category === state.category;
      const haystack = [item.title, item.description, item.category, ...(item.tags || [])]
        .join(" ")
        .toLowerCase();
      const searchOk = !q || haystack.includes(q);
      return catOk && searchOk;
    });

    const grid = document.getElementById(`${prefix}-grid`);
    const empty = document.getElementById(`${prefix}-empty`);
    grid.innerHTML = "";
    filtered.forEach((item) => grid.appendChild(createProjectCard(item)));
    empty.hidden = filtered.length > 0;
  }

  function renderAll() {
    renderSiteMeta();
    renderStats();
    renderFeatured();
    renderCatalogSection("games");
    renderCatalogSection("software");
    renderCatalogSection("blog");
  }

  function bindEmbedStage(prefix) {
    const stage = document.getElementById(`${prefix}-embed-stage`);
    const frame = document.getElementById(`${prefix}-embed-frame`);
    const wrap = stage.querySelector(".embed-frame-wrap");

    document.getElementById(`${prefix}-embed-reload`).addEventListener("click", () => {
      if (frame.src && frame.src !== "about:blank") {
        frame.src = frame.src;
      }
    });

    document.getElementById(`${prefix}-embed-fullscreen`).addEventListener("click", () => {
      if (wrap.requestFullscreen) {
        wrap.requestFullscreen().catch(() => {});
      }
    });

    document.getElementById(`${prefix}-embed-close`).addEventListener("click", () => {
      frame.src = "about:blank";
      stage.hidden = true;
    });
  }

  async function loadCatalog() {
    bannerEl.hidden = true;
    try {
      const res = await fetch("projects.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      catalog = await res.json();
      renderAll();
    } catch {
      bannerEl.innerHTML =
        "Could not fetch <code>projects.json</code>. Make sure the site is served over HTTP (for example <code>python server.py</code>).";
      bannerEl.hidden = false;
      renderAll();
    }
  }

  applyTheme(localStorage.getItem(THEME_KEY) || "dark");
  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    applyTheme(current === "light" ? "dark" : "light");
  });

  navToggle.addEventListener("click", () => {
    const isOpen = navLinksWrap.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  document.querySelectorAll("[data-tab], [data-tab-jump], [data-nav]").forEach((el) => {
    el.addEventListener("click", (e) => {
      const tab = el.dataset.tab || el.dataset.tabJump || el.dataset.nav;
      if (tab) {
        e.preventDefault();
        setActiveTab(tab);
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
  });

  window.addEventListener("hashchange", () => {
    const hashTab = window.location.hash.replace("#", "").toLowerCase();
    setActiveTab(hashTab || "home", false);
  });

  document.getElementById("games-search").addEventListener("input", (e) => {
    filterState.game.search = e.target.value;
    renderCatalogSection("game");
  });

  document.getElementById("software-search").addEventListener("input", (e) => {
    filterState.software.search = e.target.value;
    renderCatalogSection("software");
  });
  document.getElementById("blog-search").addEventListener("input", (e) => {
    filterState.blog.search = e.target.value;
    renderCatalogSection("blog");
  });
  bindEmbedStage("games");
  bindEmbedStage("software");
  
  document.getElementById("footer-year").textContent = String(new Date().getFullYear());

  const initialTab = window.location.hash.replace("#", "").toLowerCase();
  setActiveTab(initialTab || "home", false);
  loadCatalog();
})();
