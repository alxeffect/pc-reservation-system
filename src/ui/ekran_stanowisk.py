"""Ekran przeglądania stanowisk i sprawdzania dostępności w wybranym terminie."""
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src import config


class EkranStanowisk(ttk.Frame):
    def __init__(self, rodzic, rezerwacja_service):
        super().__init__(rodzic, padding=10)
        self.service = rezerwacja_service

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

        ttk.Button(formularz, text="Pokaż wolne w terminie",
                   command=self.pokaz_wolne).grid(row=0, column=6, padx=10)
        ttk.Button(formularz, text="Pokaż wszystkie",
                   command=self.pokaz_wszystkie).grid(row=0, column=7)

        # Tabela stanowisk
        kolumny = ("numer", "procesor", "ram", "karta", "status")
        self.tabela = ttk.Treeview(self, columns=kolumny, show="headings", height=12)
        for kolumna, naglowek, szerokosc in (
            ("numer", "Numer", 70), ("procesor", "Procesor", 180),
            ("ram", "RAM (GB)", 90), ("karta", "Karta graficzna", 180),
            ("status", "Status", 120),
        ):
            self.tabela.heading(kolumna, text=naglowek)
            self.tabela.column(kolumna, width=szerokosc, anchor="center")
        self.tabela.pack(fill="both", expand=True)

        self.info = ttk.Label(self, text="")
        self.info.pack(anchor="w", pady=5)

        self.pokaz_wszystkie()

    def _wypelnij(self, stanowiska, opis):
        self.tabela.delete(*self.tabela.get_children())
        for s in stanowiska:
            status = "Dostępne" if s.czy_dostepne() else "Niedostępne"
            self.tabela.insert("", "end",
                               values=(s.numer, s.procesor, s.ram_gb, s.karta_graficzna, status))
        self.info.config(text=f"{opis}: {len(stanowiska)}")

    def pokaz_wszystkie(self):
        self._wypelnij(self.service.lista_stanowisk(), "Wszystkie stanowiska")

    def pokaz_wolne(self):
        try:
            data = date.fromisoformat(self.data_var.get().strip())
        except ValueError:
            messagebox.showerror("Błąd", "Podaj datę w formacie RRRR-MM-DD, np. 2026-12-05.")
            return
        try:
            od, do = self.od_var.get(), self.do_var.get()
        except tk.TclError:
            messagebox.showerror("Błąd", "Godziny muszą być liczbami całkowitymi.")
            return
        try:
            wolne = self.service.znajdz_wolne_stanowiska(data, od, do)
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self._wypelnij(wolne, f"Wolne stanowiska {data} {od}:00–{do}:00")
