"""Zakładka klienta (na razie pusta, rozbudujemy w kolejnych etapach)."""
from tkinter import ttk


class PanelKlienta(ttk.Frame):
    def __init__(self, rodzic):
        super().__init__(rodzic, padding=20)
        ttk.Label(self, text="Panel klienta: stanowiska, dostępność, rezerwacje").pack()
