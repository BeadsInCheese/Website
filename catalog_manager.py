"""Standalone desktop GUI application to manage projects.json.

Run with:
    python catalog_manager.py
"""

from __future__ import annotations

import json
import re
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

CATALOG_PATH = Path(__file__).resolve().parent / "projects.json"


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "project"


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


class CatalogManagerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("aarnituli — Catalog Manager")
        self.root.geometry("920x640")
        self.root.minsize(780, 540)

        self.catalog = self.load_catalog()
        self.selected_index: int | None = None

        self._build_ui()
        self._refresh_list()
        self._load_site_fields()

    def load_catalog(self) -> dict:
        if CATALOG_PATH.exists():
            try:
                data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    data.setdefault("site", {})
                    data.setdefault("items", [])
                    return data
            except json.JSONDecodeError as exc:
                messagebox.showerror("Invalid JSON", f"Could not parse projects.json:\n{exc}")
        return {"site": {"name": "aarnituli"}, "items": []}

    def save_catalog(self) -> None:
        CATALOG_PATH.write_text(json.dumps(self.catalog, indent=2) + "\n", encoding="utf-8")
        self.status_var.set(f"Saved changes to {CATALOG_PATH.name}.")

    def _build_ui(self) -> None:
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 4))

        projects_tab = ttk.Frame(notebook, padding=10)
        site_tab = ttk.Frame(notebook, padding=12)
        notebook.add(projects_tab, text="Games & Misc Software")
        notebook.add(site_tab, text="Site & About Info")

        self._build_projects_tab(projects_tab)
        self._build_site_tab(site_tab)

        bottom = ttk.Frame(self.root, padding=(10, 4, 10, 10))
        bottom.pack(fill=tk.X)
        self.status_var = tk.StringVar(value=f"Editing {CATALOG_PATH}")
        ttk.Label(bottom, textvariable=self.status_var).pack(side=tk.LEFT)
        ttk.Button(bottom, text="Save projects.json", command=self.save_catalog).pack(side=tk.RIGHT)
    def _build_articles_tab(self,parent:ttk.Frame)->None:
        pass
    def _build_projects_tab(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=2)
        parent.rowconfigure(0, weight=1)

        left = ttk.Frame(parent)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        ttk.Label(left, text="Listed Items", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.listbox = tk.Listbox(left, exportselection=False)
        self.listbox.grid(row=1, column=0, sticky="nsew")
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        list_btns = ttk.Frame(left)
        list_btns.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(list_btns, text="+ New", command=self._new_item).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(list_btns, text="Up", width=4, command=lambda: self._move_item(-1)).pack(side=tk.LEFT, padx=2)
        ttk.Button(list_btns, text="Down", width=5, command=lambda: self._move_item(1)).pack(side=tk.LEFT, padx=2)
        ttk.Button(list_btns, text="Delete", command=self._delete_item).pack(side=tk.RIGHT)

        right = ttk.Frame(parent)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(1, weight=1)

        self.var_type = tk.StringVar(value="game")
        self.var_title = tk.StringVar()
        self.var_category = tk.StringVar()
        self.var_version = tk.StringVar()
        self.var_tags = tk.StringVar()
        self.var_url = tk.StringVar()
        self.var_embed = tk.StringVar()
        self.var_repo = tk.StringVar()
        self.var_download = tk.StringVar()
        self.var_featured = tk.BooleanVar(value=False)

        row = 0
        ttk.Label(right, text="Section").grid(row=row, column=0, sticky="w", pady=3)
        type_combo = ttk.Combobox(right, textvariable=self.var_type, values=("Game", "Software","Blog"), state="readonly")
        type_combo.grid(row=row, column=1, sticky="ew", pady=3)

        for label, var in [
            ("Title", self.var_title),
            ("Category", self.var_category),
            ("Version", self.var_version),
            ("Tags (comma-separated)", self.var_tags),
            ("Main URL (e.g. itch.io)", self.var_url),
        ]:
            row += 1
            ttk.Label(right, text=label).grid(row=row, column=0, sticky="w", pady=3, padx=(0, 8))
            ttk.Entry(right, textvariable=var).grid(row=row, column=1, sticky="ew", pady=3)

        row += 1
        ttk.Label(right, text="Embed URL / <iframe>").grid(row=row, column=0, sticky="w", pady=3, padx=(0, 8))
        embed_entry = ttk.Entry(right, textvariable=self.var_embed)
        embed_entry.grid(row=row, column=1, sticky="ew", pady=3)
        self.var_embed.trace_add("write", lambda *_: self._update_embed_hint())

        row += 1
        self.embed_hint_lbl = tk.Label(right, text="", anchor="w", justify="left", wraplength=440)
        self.embed_hint_lbl.grid(row=row, column=1, sticky="w", pady=(0, 4))

        for label, var in [
            ("Repo URL (optional)", self.var_repo),
            ("Download URL (optional)", self.var_download),
        ]:
            row += 1
            ttk.Label(right, text=label).grid(row=row, column=0, sticky="w", pady=3, padx=(0, 8))
            ttk.Entry(right, textvariable=var).grid(row=row, column=1, sticky="ew", pady=3)

        row += 1
        ttk.Label(right, text="Description").grid(row=row, column=0, sticky="nw", pady=4)
        self.desc_text = tk.Text(right, height=4, wrap=tk.WORD)
        self.desc_text.grid(row=row, column=1, sticky="ew", pady=4)

        row += 1
        ttk.Checkbutton(right, text="Featured on Home tab", variable=self.var_featured).grid(
            row=row, column=1, sticky="w", pady=4
        )

        row += 1
        ttk.Button(right, text="Apply & Save Item", command=self._apply_item).grid(
            row=row, column=1, sticky="w", pady=(8, 0)
        )
        self._update_embed_hint()

    def _build_site_tab(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(1, weight=1)
        self.var_site_name = tk.StringVar()
        self.var_tagline = tk.StringVar()
        self.var_about_title = tk.StringVar()
        self.var_skills = tk.StringVar()

        for row, (label, var) in enumerate(
            [
                ("Brand / Username", self.var_site_name),
                ("Hero Tagline", self.var_tagline),
                ("About Heading", self.var_about_title),
                ("Skills (comma-separated)", self.var_skills),
            ]
        ):
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 10))
            ttk.Entry(parent, textvariable=var).grid(row=row, column=1, sticky="ew", pady=4)

        ttk.Label(parent, text="About Paragraphs\n(blank line between)").grid(
            row=4, column=0, sticky="nw", pady=4, padx=(0, 10)
        )
        self.about_paras_text = tk.Text(parent, height=6, wrap=tk.WORD)
        self.about_paras_text.grid(row=4, column=1, sticky="ew", pady=4)

        ttk.Label(parent, text="Links (Label | URL,\none per line)").grid(
            row=5, column=0, sticky="nw", pady=4, padx=(0, 10)
        )
        self.links_text = tk.Text(parent, height=5, wrap=tk.WORD)
        self.links_text.grid(row=5, column=1, sticky="ew", pady=4)

        ttk.Button(parent, text="Apply & Save Site Info", command=self._apply_site).grid(
            row=6, column=1, sticky="w", pady=(8, 0)
        )

    def _update_embed_hint(self) -> None:
        raw = self.var_embed.get()
        extracted = extract_iframe_src(raw)
        if extracted != raw.strip():
            self.var_embed.set(extracted)
            return
        msg, color = get_itch_hint(extracted)
        self.embed_hint_lbl.config(text=msg, fg=color)

    def _refresh_list(self) -> None:
        self.listbox.delete(0, tk.END)
        for item in self.catalog.get("items", []):
            kind = item.get("type")
            self.listbox.insert(tk.END, f"[{kind}] {item.get('title', 'Untitled')}")

    def _on_select(self, _event: tk.Event) -> None:
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        self.selected_index = idx
        item = self.catalog["items"][idx]
        self.var_type.set(item.get("type", "game"))
        self.var_title.set(item.get("title", ""))
        self.var_category.set(item.get("category", ""))
        self.var_version.set(item.get("version", ""))
        self.var_tags.set(", ".join(item.get("tags", [])))
        self.var_url.set(item.get("url", ""))
        self.var_embed.set(item.get("embedUrl", ""))
        self.var_repo.set(item.get("repoUrl", ""))
        self.var_download.set(item.get("downloadUrl", ""))
        self.var_featured.set(bool(item.get("featured", False)))
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert("1.0", item.get("description", ""))

    def _new_item(self) -> None:
        self.selected_index = None
        self.listbox.selection_clear(0, tk.END)
        self.var_type.set("game")
        for var in (
            self.var_title,
            self.var_category,
            self.var_version,
            self.var_tags,
            self.var_url,
            self.var_embed,
            self.var_repo,
            self.var_download,
        ):
            var.set("")
        self.var_featured.set(False)
        self.desc_text.delete("1.0", tk.END)
        self.status_var.set("Ready to add a new item.")

    def _apply_item(self) -> None:
        title = self.var_title.get().strip()
        category = self.var_category.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        if not title or not category or not description:
            messagebox.showwarning("Missing Fields", "Title, Category, and Description are required.")
            return

        items = self.catalog["items"]
        existing_id = items[self.selected_index]["id"] if self.selected_index is not None else slugify(title)
        if self.selected_index is None:
            while any(x.get("id") == existing_id for x in items):
                existing_id = f"{existing_id}-1"

        entry = {
            "id": existing_id,
            "type": self.var_type.get(),
            "title": title,
            "category": category,
            "version": self.var_version.get().strip(),
            "featured": self.var_featured.get(),
            "description": description,
            "tags": [t.strip() for t in self.var_tags.get().split(",") if t.strip()],
            "url": self.var_url.get().strip(),
            "embedUrl": extract_iframe_src(self.var_embed.get()),
            "repoUrl": self.var_repo.get().strip(),
            "downloadUrl": self.var_download.get().strip(),
        }

        if self.selected_index is not None:
            items[self.selected_index] = entry
        else:
            items.append(entry)
            self.selected_index = len(items) - 1

        self.save_catalog()
        self._refresh_list()
        self.listbox.selection_set(self.selected_index)

    def _move_item(self, delta: int) -> None:
        if self.selected_index is None:
            return
        items = self.catalog["items"]
        target = self.selected_index + delta
        if 0 <= target < len(items):
            items[self.selected_index], items[target] = items[target], items[self.selected_index]
            self.selected_index = target
            self.save_catalog()
            self._refresh_list()
            self.listbox.selection_set(target)

    def _delete_item(self) -> None:
        if self.selected_index is None:
            return
        del self.catalog["items"][self.selected_index]
        self.save_catalog()
        self._refresh_list()
        self._new_item()

    def _load_site_fields(self) -> None:
        site = self.catalog.get("site", {})
        self.var_site_name.set(site.get("name", "aarnituli"))
        self.var_tagline.set(site.get("tagline", ""))
        self.var_about_title.set(site.get("aboutTitle", ""))
        self.var_skills.set(", ".join(site.get("skills", [])))
        self.about_paras_text.delete("1.0", tk.END)
        self.about_paras_text.insert("1.0", "\n\n".join(site.get("aboutParagraphs", [])))
        self.links_text.delete("1.0", tk.END)
        self.links_text.insert(
            "1.0",
            "\n".join(f"{l.get('label', '')} | {l.get('url', '')}" for l in site.get("links", [])),
        )

    def _apply_site(self) -> None:
        paras = [
            p.strip()
            for p in re.split(r"\n\s*\n", self.about_paras_text.get("1.0", tk.END).strip())
            if p.strip()
        ]
        links = []
        for line in self.links_text.get("1.0", tk.END).splitlines():
            if "|" in line:
                label, url = line.split("|", 1)
                if label.strip() and url.strip():
                    links.append({"label": label.strip(), "url": url.strip()})

        self.catalog["site"] = {
            "name": self.var_site_name.get().strip() or "aarnituli",
            "tagline": self.var_tagline.get().strip(),
            "aboutTitle": self.var_about_title.get().strip(),
            "aboutParagraphs": paras,
            "skills": [s.strip() for s in self.var_skills.get().split(",") if s.strip()],
            "links": links,
        }
        self.save_catalog()


def main() -> None:
    root = tk.Tk()
    CatalogManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
