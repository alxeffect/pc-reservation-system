"""Główne okno aplikacji z zakładkami."""
import tkinter as tk
from tkinter import ttk

from src import database
from src.services.klient_service import KlientService
from src.services.konto_service import KontoService
from src.services.pracownik_service import PracownikService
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
        self.pracownik_service = PracownikService(self.conn)
        self.klient_service = KlientService(self.conn)
        self.protocol("WM_DELETE_WINDOW", self._zamknij)

        zakladki = ttk.Notebook(self)
        zakladki.pack(fill="both", expand=True)
        self.panel_pracownika = PanelPracownika(
            zakladki, self.pracownik_service, self.rezerwacja_service, self.klient_service)
        zakladki.add(PanelKlienta(zakladki, self.konto_service, self.rezerwacja_service),
                     text="Klient")
        zakladki.add(self.panel_pracownika, text="Pracownik")
        zakladki.bind("<<NotebookTabChanged>>", self._po_zmianie_zakladki)

    def _po_zmianie_zakladki(self, zdarzenie):
        # Terminal jest wspólny: wyjście z zakładki pracownika = wylogowanie
        if zdarzenie.widget.select() != str(self.panel_pracownika):
            self.panel_pracownika.wyloguj()

    def _zamknij(self):
        self.conn.close()
        self.destroy()
