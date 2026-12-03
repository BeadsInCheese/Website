// Card builders. One entry point (`createCard`) dispatches on item type.

import { TYPE_META } from "../config.js";
import { postHash } from "../router.js";
import { el } from "../utils/dom.js";
import { formatDate } from "../utils/format.js";
import { isExternalUrl, isSafeUrl } from "../utils/url.js";
import { openEmbed } from "./embed.js";

function externalLink(className, href, label) {
  return el("a", { class: className, href, target: "_blank", rel: "noopener noreferrer" }, label);
}

function tagRow(tags) {
  if (!Array.isArray(tags) || tags.length === 0) return null;
  return el("div", { class: "tag-row" }, tags.map((t) => el("span", { class: "tag-badge", text: t })));
}

function baseCard(item, metaText, actions) {
  const meta = TYPE_META[item.type] || TYPE_META.software;
  return el(
    "article",
    { class: "feature-card card-surface" },
    el(
      "div",
      { class: "card-top" },
      el("span", { class: `pill ${meta.pill}`, text: item.category || meta.fallback }),
      el("span", { class: "muted mono", text: metaText })
    ),
    el("h3", { text: item.title || "Untitled" }),
    el("p", { text: item.description || "" }),
    tagRow(item.tags),
    el("div", { class: "card-actions" }, actions)
  );
}

function projectCard(item) {
  const isGame = item.type === "game";
  const hasEmbed = isSafeUrl(item.embedUrl);
  const actions = [];

  if (hasEmbed) {
    actions.push(
      el("button", {
        type: "button",
        class: "btn btn-primary btn-sm",
        text: isGame ? "Play Embedded" : "Open Embedded",
        on: { click: () => openEmbed(item) },
      })
    );
  }
  if (isSafeUrl(item.url)) {
    const label = isGame
      ? /itch\.io/i.test(item.url) ? "View on itch.io" : "Open Link"
      : "Launch Link";
    const cls = hasEmbed ? "btn btn-secondary btn-sm" : "btn btn-primary btn-sm";
    actions.push(externalLink(cls, item.url, label));
  }
  if (isSafeUrl(item.downloadUrl)) actions.push(externalLink("btn btn-secondary btn-sm", item.downloadUrl, "Download"));
  if (isSafeUrl(item.repoUrl)) actions.push(externalLink("btn btn-ghost btn-sm", item.repoUrl, "Source"));

  return baseCard(item, item.version || "", actions);
}

function blogCard(item) {
  const actions = [el("a", { class: "btn btn-primary btn-sm", href: postHash(item.id), text: "Read post" })];
  // Optional external link (e.g. cross-post or discussion thread).
  if (isExternalUrl(item.url)) actions.push(externalLink("btn btn-ghost btn-sm", item.url, "Link"));
  return baseCard(item, formatDate(item.date), actions);
}

export function createCard(item) {
  return item.type === "blog" ? blogCard(item) : projectCard(item);
}
