"""Główne okno aplikacji z zakładkami."""
import tkinter as tk
from tkinter import ttk

from src.ui.panel_klienta import PanelKlienta
from src.ui.panel_pracownika import PanelPracownika


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("System rezerwacji stanowisk komputerowych")
        self.geometry("900x600")

        zakladki = ttk.Notebook(self)
        zakladki.pack(fill="both", expand=True)
        zakladki.add(PanelKlienta(zakladki), text="Klient")
        zakladki.add(PanelPracownika(zakladki), text="Pracownik")
