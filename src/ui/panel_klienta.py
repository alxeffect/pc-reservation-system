"""Zakładka klienta: pasek logowania i zakładki z ekranami klienta."""
from tkinter import ttk

from src.ui.ekran_stanowisk import EkranStanowisk
from src.ui.okna_klienta import OknoLogowania, OknoZmianyHasla


class PanelKlienta(ttk.Frame):
    def __init__(self, rodzic, konto_service, rezerwacja_service):
        super().__init__(rodzic)
        self.konto_service = konto_service
        self.klient = None  # None = nikt nie jest zalogowany
        # Ekrany, które mają się odświeżyć po zalogowaniu, wylogowaniu i zmianie zakładki
        self.ekrany_do_odswiezenia = []

        pasek = ttk.Frame(self, padding=(10, 5))
        pasek.pack(fill="x")
        self.etykieta = ttk.Label(pasek, text="Niezalogowany")
        self.etykieta.pack(side="left")
        self.przycisk = ttk.Button(pasek, text="Zaloguj / Zarejestruj",
                                   command=self._przycisk_klikniety)
        self.przycisk.pack(side="right")

        self.zakladki = ttk.Notebook(self)
        self.zakladki.pack(fill="both", expand=True)
        self.zakladki.bind("<<NotebookTabChanged>>", lambda zdarzenie: self._odswiez_ekrany())
        self.zakladki.add(EkranStanowisk(self.zakladki, rezerwacja_service), text="Stanowiska")

    def aktualny_klient(self):
        """Zwraca zalogowanego klienta albo None. Używają tego ekrany klienta."""
        return self.klient

    def _przycisk_klikniety(self):
        if self.klient is not None:
            self._ustaw_klienta(None)  # wylogowanie
        else:
            OknoLogowania(self, self.konto_service, self._po_zalogowaniu)

    def _po_zalogowaniu(self, klient):
        if klient.wymaga_zmiany_hasla:
            OknoZmianyHasla(self, self.konto_service, klient, self._ustaw_klienta)
        else:
            self._ustaw_klienta(klient)

    def _ustaw_klienta(self, klient):
        self.klient = klient
        if klient is None:
            self.etykieta.config(text="Niezalogowany")
            self.przycisk.config(text="Zaloguj / Zarejestruj")
        else:
            self.etykieta.config(
                text=f"Zalogowany: {klient.imie} {klient.nazwisko} ({klient.telefon})")
            self.przycisk.config(text="Wyloguj")
        self._odswiez_ekrany()

    def _odswiez_ekrany(self):
        for ekran in self.ekrany_do_odswiezenia:
            ekran.odswiez()
