"""Reusable Tk widgets shared by the manager tabs."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk


class ItemList(ttk.Frame):
    """Listbox with New / Up / Down / Delete buttons.

    The owner supplies `labeler` (item -> display text) and callbacks; the list
    only tracks which item is selected and never mutates the catalog itself.
    """

    def __init__(
        self,
        parent: tk.Misc,
        title: str,
        labeler: Callable[[dict], str],
        on_select: Callable[[dict | None], None],
        on_new: Callable[[], None],
        on_move: Callable[[int], None],
        on_delete: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self._labeler = labeler
        self._on_select = on_select
        self._shown: list[dict] = []

        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text=title, font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.listbox = tk.Listbox(self, exportselection=False)
        self.listbox.grid(row=1, column=0, sticky="nsew")
        self.listbox.bind("<<ListboxSelect>>", self._handle_select)

        buttons = ttk.Frame(self)
        buttons.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(buttons, text="+ New", command=on_new).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(buttons, text="Up", width=4, command=lambda: on_move(-1)).pack(side=tk.LEFT, padx=2)
        ttk.Button(buttons, text="Down", width=5, command=lambda: on_move(1)).pack(side=tk.LEFT, padx=2)
        ttk.Button(buttons, text="Delete", command=on_delete).pack(side=tk.RIGHT)

    @property
    def selected(self) -> dict | None:
        sel = self.listbox.curselection()
        return self._shown[sel[0]] if sel else None

    def refresh(self, items: list[dict], select: dict | None = None) -> None:
        self._shown = list(items)
        self.listbox.delete(0, tk.END)
        for item in self._shown:
            self.listbox.insert(tk.END, self._labeler(item))
        if select is not None and select in self._shown:
            index = self._shown.index(select)
            self.listbox.selection_set(index)
            self.listbox.see(index)

    def clear_selection(self) -> None:
        self.listbox.selection_clear(0, tk.END)

    def _handle_select(self, _event: tk.Event) -> None:
        item = self.selected
        if item is not None:
            self._on_select(item)


def labeled_entry(parent: ttk.Frame, row: int, label: str, var: tk.StringVar) -> ttk.Entry:
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=3, padx=(0, 8))
    entry = ttk.Entry(parent, textvariable=var)
    entry.grid(row=row, column=1, sticky="ew", pady=3)
    return entry
