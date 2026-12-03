// Minimal, dependency-free Markdown -> DOM renderer for blog posts.
// Builds nodes with createElement/textContent only (never innerHTML), so post
// content cannot inject markup. Supports: # headings, paragraphs, **bold**,
// *italic*, `code`, fenced code blocks, [links](url), ![images](url),
// - / * bullet lists, 1. numbered lists, > quotes and --- rules.

import { el } from "./dom.js";
import { isExternalUrl, isSafeUrl } from "./url.js";

const INLINE = /(`[^`\n]+`)|(\*\*[^*\n]+\*\*)|(\*[^*\n]+\*)|(!?\[[^\]\n]*\]\([^)\s]+\))/g;

function inline(text) {
  const out = [];
  let last = 0;
  for (const m of text.matchAll(INLINE)) {
    if (m.index > last) out.push(text.slice(last, m.index));
    const [token] = m;
    if (m[1]) {
      out.push(el("code", { text: token.slice(1, -1) }));
    } else if (m[2]) {
      out.push(el("strong", {}, ...inline(token.slice(2, -2))));
    } else if (m[3]) {
      out.push(el("em", {}, ...inline(token.slice(1, -1))));
    } else {
      const isImage = token.startsWith("!");
      const [, label, url] = token.slice(isImage ? 1 : 0).match(/^\[([^\]]*)\]\(([^)]+)\)$/);
      if (!isSafeUrl(url)) {
        out.push(label);
      } else if (isImage) {
        out.push(el("img", { src: url, alt: label, loading: "lazy" }));
      } else {
        const ext = isExternalUrl(url);
        out.push(
          el("a", { href: url, target: ext ? "_blank" : null, rel: ext ? "noopener noreferrer" : null }, ...inline(label))
        );
      }
    }
    last = m.index + token.length;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

const RE = {
  fence: /^```(\w*)\s*$/,
  heading: /^(#{1,4})\s+(.*)$/,
  quote: /^>\s?(.*)$/,
  ul: /^\s*[-*]\s+(.*)$/,
  ol: /^\s*\d+\.\s+(.*)$/,
  rule: /^\s*(-{3,}|\*{3,})\s*$/,
};

function isBlockStart(line) {
  return RE.fence.test(line) || RE.heading.test(line) || RE.quote.test(line) ||
    RE.ul.test(line) || RE.ol.test(line) || RE.rule.test(line);
}

export function renderMarkdown(source) {
  const lines = source.replace(/\r\n?/g, "\n").split("\n");
  const frag = document.createDocumentFragment();
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    let m;

    if (!line.trim()) {
      i++;
    } else if ((m = line.match(RE.fence))) {
      const code = [];
      i++;
      while (i < lines.length && !RE.fence.test(lines[i])) code.push(lines[i++]);
      i++; // closing fence
      frag.append(el("pre", {}, el("code", { text: code.join("\n"), class: m[1] ? `lang-${m[1]}` : null })));
    } else if ((m = line.match(RE.heading))) {
      // Post title is the page <h1>, so body "#" becomes h2.
      const level = Math.min(m[1].length + 1, 4);
      frag.append(el(`h${level}`, {}, ...inline(m[2].trim())));
      i++;
    } else if (RE.rule.test(line)) {
      frag.append(el("hr"));
      i++;
    } else if (RE.quote.test(line)) {
      const quoted = [];
      while (i < lines.length && (m = lines[i].match(RE.quote))) {
        quoted.push(m[1]);
        i++;
      }
      frag.append(el("blockquote", {}, el("p", {}, ...inline(quoted.join(" ")))));
    } else if (RE.ul.test(line) || RE.ol.test(line)) {
      const ordered = RE.ol.test(line);
      const re = ordered ? RE.ol : RE.ul;
      const items = [];
      while (i < lines.length && (m = lines[i].match(re))) {
        items.push(el("li", {}, ...inline(m[1])));
        i++;
      }
      frag.append(el(ordered ? "ol" : "ul", {}, ...items));
    } else {
      const para = [];
      while (i < lines.length && lines[i].trim() && (para.length === 0 || !isBlockStart(lines[i]))) {
        para.push(lines[i++].trim());
      }
      frag.append(el("p", {}, ...inline(para.join(" "))));
    }
  }
  return frag;
}
