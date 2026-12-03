"""Zakładka klienta."""
from tkinter import ttk

from src.ui.ekran_stanowisk import EkranStanowisk


class PanelKlienta(ttk.Frame):
    def __init__(self, rodzic, rezerwacja_service):
        super().__init__(rodzic)
        EkranStanowisk(self, rezerwacja_service).pack(fill="both", expand=True)
