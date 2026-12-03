"""Site & About info editor tab."""

from __future__ import annotations

import re
import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from .store import Catalog, split_csv
from .widgets import labeled_entry


class SiteTab(ttk.Frame):
    def __init__(self, parent: tk.Misc, catalog: Catalog, on_saved: Callable[[str], None]) -> None:
        super().__init__(parent, padding=12)
        self.catalog = catalog
        self.on_saved = on_saved
        self.columnconfigure(1, weight=1)

        self.var_name = tk.StringVar()
        self.var_tagline = tk.StringVar()
        self.var_about_title = tk.StringVar()
        self.var_skills = tk.StringVar()

        labeled_entry(self, 0, "Brand / Username", self.var_name)
        labeled_entry(self, 1, "Hero Tagline", self.var_tagline)
        labeled_entry(self, 2, "About Heading", self.var_about_title)
        labeled_entry(self, 3, "Skills (comma-separated)", self.var_skills)

        ttk.Label(self, text="About Paragraphs\n(blank line between)").grid(row=4, column=0, sticky="nw", pady=4, padx=(0, 10))
        self.paras_text = tk.Text(self, height=6, wrap=tk.WORD)
        self.paras_text.grid(row=4, column=1, sticky="ew", pady=4)

        ttk.Label(self, text="Links (Label | URL,\none per line)").grid(row=5, column=0, sticky="nw", pady=4, padx=(0, 10))
        self.links_text = tk.Text(self, height=5, wrap=tk.WORD)
        self.links_text.grid(row=5, column=1, sticky="ew", pady=4)

        ttk.Button(self, text="Apply & Save Site Info", command=self._apply).grid(row=6, column=1, sticky="w", pady=(8, 0))
        self.load()

    def load(self) -> None:
        site = self.catalog.site
        self.var_name.set(site.get("name", "aarnituli"))
        self.var_tagline.set(site.get("tagline", ""))
        self.var_about_title.set(site.get("aboutTitle", ""))
        self.var_skills.set(", ".join(site.get("skills", [])))
        self.paras_text.delete("1.0", tk.END)
        self.paras_text.insert("1.0", "\n\n".join(site.get("aboutParagraphs", [])))
        self.links_text.delete("1.0", tk.END)
        self.links_text.insert(
            "1.0", "\n".join(f"{l.get('label', '')} | {l.get('url', '')}" for l in site.get("links", []))
        )

    def _apply(self) -> None:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", self.paras_text.get("1.0", tk.END).strip()) if p.strip()]
        links = []
        for line in self.links_text.get("1.0", tk.END).splitlines():
            if "|" in line:
                label, url = (part.strip() for part in line.split("|", 1))
                if label and url:
                    links.append({"label": label, "url": url})

        self.catalog.site = {
            "name": self.var_name.get().strip() or "aarnituli",
            "tagline": self.var_tagline.get().strip(),
            "aboutTitle": self.var_about_title.get().strip(),
            "aboutParagraphs": paragraphs,
            "skills": split_csv(self.var_skills.get()),
            "links": links,
        }
        self.catalog.save()
        self.on_saved("Saved site info.")
