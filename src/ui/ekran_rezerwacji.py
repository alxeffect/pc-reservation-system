"""Ekran tworzenia rezerwacji przez zalogowanego klienta."""
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src import config
from src.ui.formatowanie import grosze_na_zl


class EkranRezerwacji(ttk.Frame):
    def __init__(self, rodzic, rezerwacja_service, pobierz_klienta):
        super().__init__(rodzic, padding=10)
        self.service = rezerwacja_service
        self.pobierz_klienta = pobierz_klienta

        # Formularz terminu
        formularz = ttk.Frame(self)
        formularz.pack(fill="x", pady=(0, 10))

        ttk.Label(formularz, text="Data (RRRR-MM-DD):").grid(row=0, column=0, padx=5)
        self.data_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(formularz, textvariable=self.data_var, width=12).grid(row=0, column=1)

        ttk.Label(formularz, text="Od godziny:").grid(row=0, column=2, padx=5)
        self.od_var = tk.IntVar(value=config.GODZINA_OTWARCIA)
        ttk.Spinbox(formularz, from_=config.GODZINA_OTWARCIA,
                    to=config.GODZINA_ZAMKNIECIA - 1,
                    textvariable=self.od_var, width=4).grid(row=0, column=3)

        ttk.Label(formularz, text="Do godziny:").grid(row=0, column=4, padx=5)
        self.do_var = tk.IntVar(value=config.GODZINA_OTWARCIA + 2)
        ttk.Spinbox(formularz, from_=config.GODZINA_OTWARCIA + 1,
                    to=config.GODZINA_ZAMKNIECIA,
                    textvariable=self.do_var, width=4).grid(row=0, column=5)

        ttk.Button(formularz, text="Szukaj wolnych stanowisk",
                   command=self.szukaj).grid(row=0, column=6, padx=10)

        # Tabela wolnych stanowisk (iid wiersza = numer stanowiska)
        kolumny = ("numer", "procesor", "ram", "karta")
        self.tabela = ttk.Treeview(self, columns=kolumny, show="headings",
                                   height=10, selectmode="browse")
        for kolumna, naglowek, szerokosc in (
            ("numer", "Numer", 70), ("procesor", "Procesor", 200),
            ("ram", "RAM (GB)", 90), ("karta", "Karta graficzna", 200),
        ):
            self.tabela.heading(kolumna, text=naglowek)
            self.tabela.column(kolumna, width=szerokosc, anchor="center")
        self.tabela.pack(fill="both", expand=True)

        self.info = ttk.Label(self, text="")
        self.info.pack(anchor="w", pady=5)

        ttk.Button(self, text="Zarezerwuj wybrane stanowisko",
                   command=self.zarezerwuj).pack(anchor="e")

    def odswiez(self):
        """Czyści wyniki wyszukiwania (wołane przy logowaniu, wylogowaniu i zmianie zakładki)."""
        self.tabela.delete(*self.tabela.get_children())
        self.info.config(text="")

    def _odczytaj_termin(self):
        """Zwraca (data, od, do) albo None, jeśli dane w formularzu są błędne."""
        try:
            data = date.fromisoformat(self.data_var.get().strip())
        except ValueError:
            messagebox.showerror("Błąd", "Podaj datę w formacie RRRR-MM-DD, np. 2026-12-05.")
            return None
        try:
            return data, self.od_var.get(), self.do_var.get()
        except tk.TclError:
            messagebox.showerror("Błąd", "Godziny muszą być liczbami całkowitymi.")
            return None

    def _pokaz_wolne(self, data, od, do):
        """Wypełnia tabelę wolnymi stanowiskami. Może zgłosić ValueError (zły termin)."""
        wolne = self.service.znajdz_wolne_stanowiska(data, od, do)
        self.tabela.delete(*self.tabela.get_children())
        for s in wolne:
            self.tabela.insert("", "end", iid=str(s.numer),
                               values=(s.numer, s.procesor, s.ram_gb, s.karta_graficzna))
        koszt = grosze_na_zl(self.service.oblicz_koszt(od, do))
        self.info.config(text=f"Wolne stanowiska: {len(wolne)}. "
                              f"Koszt rezerwacji ({do - od} h): {koszt}")

    def szukaj(self):
        termin = self._odczytaj_termin()
        if termin is None:
            return
        try:
            self._pokaz_wolne(*termin)
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))

    def zarezerwuj(self):
        klient = self.pobierz_klienta()
        if klient is None:
            messagebox.showinfo("Logowanie", "Zaloguj się, aby zarezerwować stanowisko.")
            return
        wybrane = self.tabela.selection()
        if not wybrane:
            messagebox.showinfo("Rezerwacja", "Najpierw wyszukaj wolne stanowiska "
                                              "i wybierz jedno z listy.")
            return
        termin = self._odczytaj_termin()
        if termin is None:
            return
        data, od, do = termin

        try:
            r = self.service.utworz_rezerwacje(klient, int(wybrane[0]), data, od, do)
        except ValueError as blad:
            messagebox.showerror("Nie można zarezerwować", str(blad))
            try: 
                self._pokaz_wolne(data, od, do)
            except ValueError:
                pass
            return

        messagebox.showinfo(
            "Potwierdzenie rezerwacji",
            f"Rezerwacja nr {r.id} została zapisana.\n\n"
            f"Data: {r.data.isoformat()}\n"
            f"Godziny: {r.godzina_od}:00–{r.godzina_do}:00\n"
            f"Stanowisko nr: {r.stanowisko_numer}\n"
            f"Koszt: {grosze_na_zl(r.koszt_grosze)}",
        )
        self._pokaz_wolne(data, od, do)
