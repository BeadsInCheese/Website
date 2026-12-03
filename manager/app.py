"""Main window: assembles the tabs around a shared Catalog."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from .blog_tab import BlogTab
from .projects_tab import ProjectsTab
from .site_tab import SiteTab
from .store import CATALOG_PATH, Catalog, CatalogError


class CatalogManagerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("aarnituli — Catalog Manager")
        root.geometry("980x700")
        root.minsize(820, 560)

        self.catalog = Catalog()
        try:
            self.catalog.load()
        except CatalogError as exc:
            messagebox.showerror("Invalid JSON", str(exc))

        self.status = tk.StringVar(value=f"Editing {CATALOG_PATH}")

        notebook = ttk.Notebook(root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 4))
        notebook.add(ProjectsTab(notebook, self.catalog, self.status.set), text="Games & Misc Software")
        notebook.add(BlogTab(notebook, self.catalog, self.status.set), text="Blog")
        notebook.add(SiteTab(notebook, self.catalog, self.status.set), text="Site & About Info")

        bottom = ttk.Frame(root, padding=(10, 4, 10, 10))
        bottom.pack(fill=tk.X)
        ttk.Label(bottom, textvariable=self.status).pack(side=tk.LEFT)


def main() -> None:
    root = tk.Tk()
    CatalogManagerApp(root)
    root.mainloop()
