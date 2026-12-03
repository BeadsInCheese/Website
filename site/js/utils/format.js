export function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(`${iso}T00:00:00Z`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
}

export function readingTime(text) {
  const words = (text.match(/\S+/g) || []).length;
  return `${Math.max(1, Math.round(words / 200))} min read`;
}

// Newest first; items without a date sort last.
export function byDateDesc(a, b) {
  return (b.date || "").localeCompare(a.date || "");
}
