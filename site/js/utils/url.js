// URL validation. Catalog data is user-edited JSON, so never trust it blindly.

export function isSafeUrl(raw, allowMailto = false) {
  if (!raw || typeof raw !== "string") return false;
  const trimmed = raw.trim();
  if (!trimmed) return false;
  if (/^(https?:\/\/|\/|\.\/|\.\.\/)/i.test(trimmed)) return true;
  if (allowMailto && /^mailto:/i.test(trimmed)) return true;
  // Relative paths are fine; anything with another scheme (javascript:, data:...) is not.
  return !/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(trimmed);
}

export function isItchWidgetUrl(url) {
  return /^https?:\/\/(?:www\.)?itch\.io\/embed\/\d+/i.test(url || "");
}

export function isExternalUrl(url) {
  return /^https?:\/\//i.test(url || "");
}
