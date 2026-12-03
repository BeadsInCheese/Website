"""Games & Misc Software editor tab."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk

from .store import PROJECT_TYPES, Catalog, extract_iframe_src, get_itch_hint, split_csv
from .widgets import ItemList, labeled_entry

TYPE_LABELS = {"game": "Game", "software": "Software"}
LABEL_TO_TYPE = {label: kind for kind, label in TYPE_LABELS.items()}


class ProjectsTab(ttk.Frame):
    def __init__(self, parent: tk.Misc, catalog: Catalog, on_saved: Callable[[str], None]) -> None:
        super().__init__(parent, padding=10)
        self.catalog = catalog
        self.on_saved = on_saved
        self.current: dict | None = None

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(0, weight=1)

        self.list = ItemList(
            self,
            "Games & Software",
            lambda i: f"[{i.get('type')}] {i.get('title', 'Untitled')}",
            self._load_item,
            self._new_item,
            self._move,
            self._delete,
        )
        self.list.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self._build_form()
        self.refresh()

    def _build_form(self) -> None:
        form = ttk.Frame(self)
        form.grid(row=0, column=1, sticky="nsew")
        form.columnconfigure(1, weight=1)

        self.var_type = tk.StringVar(value=TYPE_LABELS["game"])
        self.var_title = tk.StringVar()
        self.var_category = tk.StringVar()
        self.var_version = tk.StringVar()
        self.var_tags = tk.StringVar()
        self.var_url = tk.StringVar()
        self.var_embed = tk.StringVar()
        self.var_repo = tk.StringVar()
        self.var_download = tk.StringVar()
        self.var_featured = tk.BooleanVar(value=False)

        ttk.Label(form, text="Section").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Combobox(
            form, textvariable=self.var_type, values=list(TYPE_LABELS.values()), state="readonly"
        ).grid(row=0, column=1, sticky="ew", pady=3)

        row = 1
        for label, var in (
            ("Title", self.var_title),
            ("Category", self.var_category),
            ("Version", self.var_version),
            ("Tags (comma-separated)", self.var_tags),
            ("Main URL (e.g. itch.io)", self.var_url),
            ("Embed URL / <iframe>", self.var_embed),
        ):
            labeled_entry(form, row, label, var)
            row += 1
        self.var_embed.trace_add("write", lambda *_: self._update_embed_hint())

        self.embed_hint = tk.Label(form, text="", anchor="w", justify="left", wraplength=440)
        self.embed_hint.grid(row=row, column=1, sticky="w", pady=(0, 4))
        row += 1

        for label, var in (("Repo URL (optional)", self.var_repo), ("Download URL (optional)", self.var_download)):
            labeled_entry(form, row, label, var)
            row += 1

        ttk.Label(form, text="Description").grid(row=row, column=0, sticky="nw", pady=4)
        self.desc_text = tk.Text(form, height=4, wrap=tk.WORD)
        self.desc_text.grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        ttk.Checkbutton(form, text="Featured on Home tab", variable=self.var_featured).grid(
            row=row, column=1, sticky="w", pady=4
        )
        row += 1
        ttk.Button(form, text="Apply & Save Item", command=self._apply).grid(row=row, column=1, sticky="w", pady=(8, 0))
        self._update_embed_hint()

    # -- helpers -----------------------------------------------------
    def refresh(self, select: dict | None = None) -> None:
        self.list.refresh(self.catalog.of_kind("project"), select)

    def _update_embed_hint(self) -> None:
        raw = self.var_embed.get()
        extracted = extract_iframe_src(raw)
        if extracted != raw.strip():
            self.var_embed.set(extracted)
            return
        message, colour = get_itch_hint(extracted)
        self.embed_hint.config(text=message, fg=colour)

    # -- actions -----------------------------------------------------
    def _load_item(self, item: dict | None) -> None:
        self.current = item
        item = item or {}
        self.var_type.set(TYPE_LABELS.get(item.get("type", "game"), TYPE_LABELS["game"]))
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
        self.list.clear_selection()
        self._load_item(None)
        self.on_saved("Ready to add a new item.")

    def _apply(self) -> None:
        title = self.var_title.get().strip()
        category = self.var_category.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        if not (title and category and description):
            messagebox.showwarning("Missing Fields", "Title, Category, and Description are required.")
            return

        entry = {
            "type": LABEL_TO_TYPE.get(self.var_type.get(), PROJECT_TYPES[0]),
            "title": title,
            "category": category,
            "version": self.var_version.get().strip(),
            "featured": self.var_featured.get(),
            "description": description,
            "tags": split_csv(self.var_tags.get()),
            "url": self.var_url.get().strip(),
            "embedUrl": extract_iframe_src(self.var_embed.get()),
            "repoUrl": self.var_repo.get().strip(),
            "downloadUrl": self.var_download.get().strip(),
        }
        original_id = self.current["id"] if self.current else None
        self.current = self.catalog.upsert(entry, original_id)
        self.catalog.save()
        self.refresh(self.current)
        self.on_saved(f"Saved '{title}'.")

    def _move(self, delta: int) -> None:
        item = self.list.selected
        if item is None:
            return
        self.catalog.move(item, delta, "project")
        self.catalog.save()
        self.refresh(item)

    def _delete(self) -> None:
        item = self.list.selected
        if item is None:
            return
        if not messagebox.askyesno("Delete item", f"Delete '{item.get('title', 'Untitled')}'?"):
            return
        self.catalog.delete(item)
        self.catalog.save()
        self.refresh()
        self._load_item(None)
        self.on_saved("Item deleted.")
