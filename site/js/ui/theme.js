import { THEME_KEY } from "../config.js";
import { $ } from "../utils/dom.js";

function stored() {
  try {
    return localStorage.getItem(THEME_KEY);
  } catch {
    return null;
  }
}

function apply(theme) {
  const resolved = theme === "light" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", resolved);
  try {
    localStorage.setItem(THEME_KEY, resolved);
  } catch {
    /* storage unavailable: theme just won't persist */
  }
  $("theme-icon").textContent = resolved === "light" ? "☾" : "☼";
  $("theme-toggle").setAttribute(
    "aria-label",
    resolved === "light" ? "Switch to dark theme" : "Switch to light theme"
  );
}

export function initTheme() {
  apply(stored() || "dark");
  $("theme-toggle").addEventListener("click", () => {
    apply(document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light");
  });
}
