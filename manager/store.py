"""Catalog data layer: no GUI imports, so it is easy to test."""

from __future__ import annotations

import json
import re
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent / "site"
CATALOG_PATH = SITE_DIR / "projects.json"
POSTS_DIR = SITE_DIR / "posts"

PROJECT_TYPES = ("game", "software")
BLOG_TYPE = "blog"


class CatalogError(Exception):
    """Raised when projects.json exists but cannot be used."""


def slugify(text: str, fallback: str = "item") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or fallback


def unique_id(base: str, taken: set[str]) -> str:
    candidate, n = base, 1
    while candidate in taken:
        n += 1
        candidate = f"{base}-{n}"
    return candidate


def extract_iframe_src(raw: str) -> str:
    text = raw.strip()
    if "<iframe" in text.lower():
        match = re.search(r'\bsrc\s*=\s*["\']([^"\']+)["\']', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return text


def get_itch_hint(url: str) -> tuple[str, str]:
    if re.match(r"^https?://[a-z0-9-]+\.itch\.io/", url, re.IGNORECASE):
        return (
            "Warning: Standard *.itch.io/game pages block iframes. Use itch.io/embed-upload/... or itch.io/embed/...",
            "#b91c1c",
        )
    if re.match(r"^https?://(?:www\.)?itch\.io/embed/\d+", url, re.IGNORECASE):
        return ("Detected itch.io Widget URL (renders as a compact banner).", "#0369a1")
    if re.match(r"^https?://(?:www\.)?itch\.io/embed-upload/", url, re.IGNORECASE):
        return ("Detected itch.io HTML5 Embed Game URL (renders 16:9).", "#047857")
    return ("Tip: You can paste a full itch.io <iframe> snippet here.", "#475569")


def split_csv(text: str) -> list[str]:
    return [part.strip() for part in text.split(",") if part.strip()]


class Catalog:
    """In-memory view of projects.json plus the markdown posts beside it."""

    def __init__(self, path: Path = CATALOG_PATH, posts_dir: Path = POSTS_DIR) -> None:
        self.path = path
        self.posts_dir = posts_dir
        self.data: dict = {"site": {"name": "aarnituli"}, "items": []}

    # -- persistence -------------------------------------------------
    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CatalogError(f"Could not parse {self.path.name}:\n{exc}") from exc
        if not isinstance(data, dict):
            raise CatalogError(f"{self.path.name} must contain a JSON object.")
        data.setdefault("site", {})
        data.setdefault("items", [])
        self.data = data

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Write to a temp file first so a crash can't leave half a catalog behind.
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(self.path)

    # -- accessors ---------------------------------------------------
    @property
    def site(self) -> dict:
        return self.data["site"]

    @site.setter
    def site(self, value: dict) -> None:
        self.data["site"] = value

    @property
    def items(self) -> list[dict]:
        return self.data["items"]

    def of_kind(self, kind: str) -> list[dict]:
        """Items for a tab: 'project' (games + software) or 'blog'."""
        wanted = PROJECT_TYPES if kind == "project" else (BLOG_TYPE,)
        return [i for i in self.items if i.get("type") in wanted]

    def upsert(self, entry: dict, original_id: str | None = None) -> dict:
        """Insert a new item or replace the one with `original_id`. Returns the stored entry."""
        taken = {i.get("id", "") for i in self.items if i.get("id") != original_id}
        if original_id is None:
            entry["id"] = unique_id(entry.get("id") or slugify(entry["title"]), taken)
        else:
            entry["id"] = original_id
        for index, item in enumerate(self.items):
            if item.get("id") == original_id and original_id is not None:
                self.items[index] = entry
                return entry
        self.items.append(entry)
        return entry

    def move(self, item: dict, delta: int, kind: str) -> None:
        """Swap `item` with its neighbour among items of the same kind."""
        group = self.of_kind(kind)
        pos = group.index(item) + delta
        if not 0 <= pos < len(group):
            return
        a, b = self.items.index(item), self.items.index(group[pos])
        self.items[a], self.items[b] = self.items[b], self.items[a]

    def delete(self, item: dict) -> None:
        self.items.remove(item)

    # -- blog posts --------------------------------------------------
    def post_path(self, item_id: str) -> Path:
        return self.posts_dir / f"{item_id}.md"

    def read_post(self, item_id: str) -> str:
        path = self.post_path(item_id)
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def write_post(self, item_id: str, body: str) -> None:
        self.posts_dir.mkdir(parents=True, exist_ok=True)
        self.post_path(item_id).write_text(body.rstrip() + "\n", encoding="utf-8")
