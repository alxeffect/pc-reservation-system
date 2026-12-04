"""Zakładka pracownika: ekran PIN-u, a po zalogowaniu zakładki administracyjne."""
import tkinter as tk
from tkinter import messagebox, ttk

from src.ui.ekran_pracownik_cennik import EkranCennika
from src.ui.ekran_pracownik_stanowiska import EkranStanowiskPracownika
from src.ui.ekran_pracownik_klienci import EkranKlientowPracownika
from src.ui.ekran_pracownik_rezerwacje import EkranRezerwacjiPracownika


class PanelPracownika(ttk.Frame):
    def __init__(self, rodzic, pracownik_service, rezerwacja_service, klient_service):
        super().__init__(rodzic)
        self.pracownik_service = pracownik_service
        self.rezerwacja_service = rezerwacja_service
        self.klient_service = klient_service
        self.zalogowany = False
        # Ekrany odświeżane po zalogowaniu i przy zmianie zakładki
        self.ekrany_do_odswiezenia = []

        self._zbuduj_ekran_pin()
        self._zbuduj_panel()
        self._pokaz_pin()

    # ----- ekran PIN-u -----

    def _zbuduj_ekran_pin(self):
        self.ramka_pin = ttk.Frame(self, padding=40)
        ttk.Label(self.ramka_pin, text="Panel pracownika. Podaj kod PIN.").pack(pady=10)
        self.pin_var = tk.StringVar()
        pole = ttk.Entry(self.ramka_pin, textvariable=self.pin_var, show="*",
                         width=15, justify="center")
        pole.pack(pady=5)
        pole.bind("<Return>", lambda zdarzenie: self._wejdz())
        ttk.Button(self.ramka_pin, text="Wejdź", command=self._wejdz).pack(pady=10)

    def _wejdz(self):
        poprawny = self.pracownik_service.zaloguj(self.pin_var.get())
        self.pin_var.set("")
        if not poprawny:
            messagebox.showerror("Błąd", "Nieprawidłowy kod PIN.")
            return
        self.zalogowany = True
        self._pokaz_panel()

    # ----- panel po zalogowaniu -----

    def _zbuduj_panel(self):
        self.ramka_panel = ttk.Frame(self)

        pasek = ttk.Frame(self.ramka_panel, padding=(10, 5))
        pasek.pack(fill="x")
        ttk.Label(pasek, text="Zalogowany jako pracownik (administrator)").pack(side="left")
        ttk.Button(pasek, text="Wyloguj", command=self.wyloguj).pack(side="right")

        self.zakladki = ttk.Notebook(self.ramka_panel)
        self.zakladki.pack(fill="both", expand=True)
        self.zakladki.bind("<<NotebookTabChanged>>", lambda zdarzenie: self._odswiez_ekrany())

        self._dodaj_ekran(EkranStanowiskPracownika(self.zakladki, self.pracownik_service),
                          "Stanowiska")
        self._dodaj_ekran(EkranCennika(self.zakladki, self.pracownik_service), "Cennik")
        self._dodaj_ekran(
            EkranRezerwacjiPracownika(self.zakladki, self.pracownik_service,
                                      self.rezerwacja_service, self.klient_service),
            "Rezerwacje")
        self._dodaj_ekran(EkranKlientowPracownika(self.zakladki, self.klient_service),
                          "Klienci")


    def _dodaj_ekran(self, ekran, tytul):
        self.zakladki.add(ekran, text=tytul)
        self.ekrany_do_odswiezenia.append(ekran)

    def _odswiez_ekrany(self):
        for ekran in self.ekrany_do_odswiezenia:
            ekran.odswiez()

    # ----- przełączanie widoków -----

    def _pokaz_pin(self):
        self.ramka_panel.pack_forget()
        self.ramka_pin.pack(expand=True)

    def _pokaz_panel(self):
        self.ramka_pin.pack_forget()
        self.ramka_panel.pack(fill="both", expand=True)
        self.zakladki.select(0)
        self._odswiez_ekrany()

    def wyloguj(self):
        if self.zalogowany:
            self.zalogowany = False
            self._pokaz_pin()
