"""Główne okno aplikacji z zakładkami."""
import tkinter as tk
from tkinter import ttk

from src import database
from src.services.konto_service import KontoService
from src.services.rezerwacja_service import RezerwacjaService
from src.ui.panel_klienta import PanelKlienta
from src.ui.panel_pracownika import PanelPracownika


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("System rezerwacji stanowisk komputerowych")
        self.geometry("900x600")

        # Jedno połączenie z bazą na całą aplikację
        self.conn = database.polacz()
        database.inicjalizuj(self.conn)
        self.konto_service = KontoService(self.conn)
        self.rezerwacja_service = RezerwacjaService(self.conn)
        self.protocol("WM_DELETE_WINDOW", self._zamknij)

        zakladki = ttk.Notebook(self)
        zakladki.pack(fill="both", expand=True)
        zakladki.add(PanelKlienta(zakladki, self.konto_service, self.rezerwacja_service),
                     text="Klient")
        zakladki.add(PanelPracownika(zakladki), text="Pracownik")

    def _zamknij(self):
        self.conn.close()
        self.destroy()
