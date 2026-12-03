"""Blog editor tab: metadata goes in projects.json, the body in site/posts/<id>.md."""

from __future__ import annotations

import re
import tkinter as tk
from collections.abc import Callable
from datetime import date
from tkinter import messagebox, ttk

from .store import BLOG_TYPE, Catalog, split_csv
from .widgets import ItemList, labeled_entry

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class BlogTab(ttk.Frame):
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
            "Posts",
            lambda i: f"{i.get('date', '----------')}  {i.get('title', 'Untitled')}",
            self._load_item,
            self._new_post,
            self._move,
            self._delete,
        )
        self.list.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self._build_form()
        self.refresh()
        self._new_post()

    def _build_form(self) -> None:
        form = ttk.Frame(self)
        form.grid(row=0, column=1, sticky="nsew")
        form.columnconfigure(1, weight=1)
        form.rowconfigure(5, weight=1)

        self.var_title = tk.StringVar()
        self.var_category = tk.StringVar()
        self.var_date = tk.StringVar()
        self.var_tags = tk.StringVar()
        self.var_featured = tk.BooleanVar(value=False)

        labeled_entry(form, 0, "Title", self.var_title)
        labeled_entry(form, 1, "Category", self.var_category)
        labeled_entry(form, 2, "Date (YYYY-MM-DD)", self.var_date)
        labeled_entry(form, 3, "Tags (comma-separated)", self.var_tags)

        ttk.Label(form, text="Summary").grid(row=4, column=0, sticky="nw", pady=4)
        self.summary_text = tk.Text(form, height=3, wrap=tk.WORD)
        self.summary_text.grid(row=4, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Post body\n(Markdown)").grid(row=5, column=0, sticky="nw", pady=4)
        body_frame = ttk.Frame(form)
        body_frame.grid(row=5, column=1, sticky="nsew", pady=4)
        body_frame.rowconfigure(0, weight=1)
        body_frame.columnconfigure(0, weight=1)
        self.body_text = tk.Text(body_frame, height=12, wrap=tk.WORD, undo=True)
        self.body_text.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(body_frame, command=self.body_text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.body_text.config(yscrollcommand=scroll.set)

        ttk.Checkbutton(form, text="Featured on Home tab", variable=self.var_featured).grid(
            row=6, column=1, sticky="w", pady=4
        )
        ttk.Button(form, text="Apply & Save Post", command=self._apply).grid(row=7, column=1, sticky="w", pady=(8, 0))

    def refresh(self, select: dict | None = None) -> None:
        self.list.refresh(self.catalog.of_kind("blog"), select)

    def _load_item(self, item: dict | None) -> None:
        self.current = item
        item = item or {}
        self.var_title.set(item.get("title", ""))
        self.var_category.set(item.get("category", ""))
        self.var_date.set(item.get("date", date.today().isoformat() if not item else ""))
        self.var_tags.set(", ".join(item.get("tags", [])))
        self.var_featured.set(bool(item.get("featured", False)))
        self.summary_text.delete("1.0", tk.END)
        self.summary_text.insert("1.0", item.get("description", ""))
        self.body_text.delete("1.0", tk.END)
        if item.get("id"):
            self.body_text.insert("1.0", self.catalog.read_post(item["id"]))
        self.body_text.edit_reset()

    def _new_post(self) -> None:
        self.list.clear_selection()
        self._load_item(None)
        self.on_saved("Ready to write a new post.")

    def _apply(self) -> None:
        title = self.var_title.get().strip()
        summary = self.summary_text.get("1.0", tk.END).strip()
        body = self.body_text.get("1.0", tk.END).strip()
        post_date = self.var_date.get().strip()

        if not (title and summary and body):
            messagebox.showwarning("Missing Fields", "Title, Summary and Post body are required.")
            return
        if not DATE_RE.match(post_date):
            messagebox.showwarning("Invalid date", "Use the format YYYY-MM-DD, e.g. 2026-12-02.")
            return

        entry = {
            "type": BLOG_TYPE,
            "title": title,
            "category": self.var_category.get().strip() or "General",
            "date": post_date,
            "featured": self.var_featured.get(),
            "description": summary,
            "tags": split_csv(self.var_tags.get()),
        }
        original_id = self.current["id"] if self.current else None
        stored = self.catalog.upsert(entry, original_id)
        self.catalog.write_post(stored["id"], body)
        self.catalog.save()
        self.current = stored
        self.refresh(stored)
        self.on_saved(f"Saved post '{title}' (posts/{stored['id']}.md).")

    def _move(self, delta: int) -> None:
        item = self.list.selected
        if item is None:
            return
        self.catalog.move(item, delta, "blog")
        self.catalog.save()
        self.refresh(item)

    def _delete(self) -> None:
        item = self.list.selected
        if item is None:
            return
        if not messagebox.askyesno(
            "Delete post",
            f"Delete '{item.get('title', 'Untitled')}' from the catalog?\n\n"
            "The markdown file in site/posts/ is kept so nothing is lost.",
        ):
            return
        self.catalog.delete(item)
        self.catalog.save()
        self.refresh()
        self._new_post()
