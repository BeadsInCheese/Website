// Small DOM helpers. Everything is built with textContent/createElement (no innerHTML).

export const $ = (id) => document.getElementById(id);

/**
 * el("a", { class: "btn", href: "#x", on: { click: fn } }, "Label", childNode)
 * Special props: class, text, on. `true` sets a boolean attribute; null/false are skipped.
 */
export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value == null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key === "on") {
      for (const [evt, handler] of Object.entries(value)) node.addEventListener(evt, handler);
    } else node.setAttribute(key, value === true ? "" : value);
  }
  node.append(...children.flat().filter((c) => c != null && c !== false));
  return node;
}

export function clear(node) {
  node.replaceChildren();
}
