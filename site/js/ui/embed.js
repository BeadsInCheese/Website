// Embed stages ("play in page" panels) for games and software.

import { TYPE_META } from "../config.js";
import { goto } from "../router.js";
import { $ } from "../utils/dom.js";
import { isItchWidgetUrl, isSafeUrl } from "../utils/url.js";

export function openEmbed(item) {
  const prefix = TYPE_META[item.type]?.embedPrefix;
  if (!prefix || !isSafeUrl(item.embedUrl)) return;

  goto(`#${TYPE_META[item.type].tab}`);

  const stage = $(`${prefix}-embed-stage`);
  stage.querySelector(".embed-frame-wrap").classList.toggle("widget-mode", isItchWidgetUrl(item.embedUrl));
  $(`${prefix}-embed-title`).textContent = item.title || "Embedded View";
  $(`${prefix}-embed-popout`).href = isSafeUrl(item.url) ? item.url : item.embedUrl;
  $(`${prefix}-embed-frame`).src = item.embedUrl;

  stage.hidden = false;
  stage.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

export function bindEmbedStage(prefix) {
  const stage = $(`${prefix}-embed-stage`);
  const frame = $(`${prefix}-embed-frame`);
  const wrap = stage.querySelector(".embed-frame-wrap");

  $(`${prefix}-embed-reload`).addEventListener("click", () => {
    const src = frame.getAttribute("src");
    if (src && src !== "about:blank") frame.src = src;
  });

  $(`${prefix}-embed-fullscreen`).addEventListener("click", () => {
    wrap.requestFullscreen?.().catch(() => {});
  });

  $(`${prefix}-embed-close`).addEventListener("click", () => {
    frame.src = "about:blank";
    stage.hidden = true;
  });
}
