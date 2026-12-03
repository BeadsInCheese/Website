// Site-wide info from catalog.site: brand, hero text, About page.

import { DEFAULT_SITE_NAME, DEFAULT_TAGLINE } from "../config.js";
import { siteInfo } from "../state.js";
import { $, clear, el } from "../utils/dom.js";
import { isSafeUrl } from "../utils/url.js";

export const siteName = () => siteInfo().name || DEFAULT_SITE_NAME;
export const baseTitle = () => `${siteName()} — Home, Games, Misc Software, Blog & About`;

const list = (value) => (Array.isArray(value) ? value : []);

export function renderSite() {
  const site = siteInfo();
  const name = siteName();

  $("site-brand-name").textContent = name;
  $("footer-brand").textContent = name;
  $("footer-year").textContent = String(new Date().getFullYear());
  document.title = baseTitle();

  const title = $("hero-title");
  clear(title);
  title.append("Welcome to ", el("span", { class: "accent-text", text: name }));
  $("hero-tagline").textContent = site.tagline || DEFAULT_TAGLINE;

  $("about-title").textContent = site.aboutTitle || `About ${name}`;

  const paragraphs = $("about-paragraphs");
  clear(paragraphs);
  paragraphs.append(...list(site.aboutParagraphs).map((text) => el("p", { text })));

  const skills = $("about-skills");
  clear(skills);
  skills.append(...list(site.skills).map((text) => el("span", { class: "chip", text })));

  const links = $("about-links");
  clear(links);
  for (const entry of list(site.links)) {
    if (!isSafeUrl(entry.url, true)) continue;
    const mail = /^mailto:/i.test(entry.url);
    links.append(
      el(
        "li",
        {},
        el(
          "a",
          { href: entry.url, target: mail ? null : "_blank", rel: mail ? null : "noopener noreferrer" },
          el("span", { text: entry.label || entry.url }),
          el("span", { class: "muted", text: "↗" })
        )
      )
    );
  }
}
