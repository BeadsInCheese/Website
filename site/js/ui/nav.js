import { TABS } from "../config.js";
import { $ } from "../utils/dom.js";

export function initNav() {
  const links = $("nav-links");
  const toggle = $("nav-toggle");
  toggle.addEventListener("click", () => {
    toggle.setAttribute("aria-expanded", String(links.classList.toggle("open")));
  });
}

/** Show the view for `tab`, highlight its nav link, close the mobile menu. */
export function showTab(tab) {
  for (const name of TABS) {
    const current = name === tab;
    const view = $(`view-${name}`);
    if (view) view.hidden = !current;
    const link = document.querySelector(`.nav-link[data-tab="${name}"]`);
    if (link) {
      link.classList.toggle("active", current);
      if (current) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
  }
  $("nav-links").classList.remove("open");
  $("nav-toggle").setAttribute("aria-expanded", "false");
}
