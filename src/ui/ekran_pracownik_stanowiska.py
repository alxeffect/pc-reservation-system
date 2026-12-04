"""Ekran pracownika: dodawanie, edycja i zmiana statusu stanowisk."""
import tkinter as tk
from tkinter import messagebox, ttk


class EkranStanowiskPracownika(ttk.Frame):
    def __init__(self, rodzic, pracownik_service):
        super().__init__(rodzic, padding=10)
        self.service = pracownik_service

        # Tabela (iid wiersza = numer stanowiska)
        kolumny = ("numer", "procesor", "ram", "karta", "status")
        self.tabela = ttk.Treeview(self, columns=kolumny, show="headings",
                                   height=10, selectmode="browse")
        for kolumna, naglowek, szerokosc in (
            ("numer", "Numer", 70), ("procesor", "Procesor", 180),
            ("ram", "RAM (GB)", 90), ("karta", "Karta graficzna", 180),
            ("status", "Status", 120),
        ):
            self.tabela.heading(kolumna, text=naglowek)
            self.tabela.column(kolumna, width=szerokosc, anchor="center")
        self.tabela.pack(fill="both", expand=True)
        self.tabela.bind("<<TreeviewSelect>>", self._wybrano)

        # Formularz
        formularz = ttk.LabelFrame(self, text="Dane stanowiska", padding=10)
        formularz.pack(fill="x", pady=10)
        self.numer_var = tk.StringVar()
        self.procesor_var = tk.StringVar()
        self.ram_var = tk.StringVar()
        self.karta_var = tk.StringVar()
        for kolumna, (etykieta, zmienna, szerokosc) in enumerate((
            ("Numer:", self.numer_var, 6), ("Procesor:", self.procesor_var, 18),
            ("RAM (GB):", self.ram_var, 6), ("Karta graficzna:", self.karta_var, 18),
        )):
            ttk.Label(formularz, text=etykieta).grid(row=0, column=2 * kolumna, padx=5)
            ttk.Entry(formularz, textvariable=zmienna, width=szerokosc).grid(
                row=0, column=2 * kolumna + 1)

        przyciski = ttk.Frame(self)
        przyciski.pack(fill="x")
        ttk.Button(przyciski, text="Dodaj nowe stanowisko",
                   command=self.dodaj).pack(side="left", padx=5)
        ttk.Button(przyciski, text="Zapisz zmiany zaznaczonego",
                   command=self.zapisz).pack(side="left", padx=5)
        ttk.Button(przyciski, text="Zmień status zaznaczonego (dostępne / niedostępne)",
                   command=self.zmien_status).pack(side="left", padx=5)

    def odswiez(self):
        self.tabela.delete(*self.tabela.get_children())
        for s in self.service.lista_stanowisk():
            status = "Dostępne" if s.czy_dostepne() else "Niedostępne"
            self.tabela.insert("", "end", iid=str(s.numer),
                               values=(s.numer, s.procesor, s.ram_gb, s.karta_graficzna, status))

    def _wybrano(self, zdarzenie):
        wybrane = self.tabela.selection()
        if not wybrane:
            return
        numer, procesor, ram, karta, _ = self.tabela.item(wybrane[0], "values")
        self.numer_var.set(numer)
        self.procesor_var.set(procesor)
        self.ram_var.set(ram)
        self.karta_var.set(karta)

    def _odczytaj_numer(self):
        try:
            return int(self.numer_var.get())
        except ValueError:
            raise ValueError("Numer stanowiska musi być liczbą całkowitą.")

    def _odczytaj_parametry(self):
        try:
            ram = int(self.ram_var.get())
        except ValueError:
            raise ValueError("RAM musi być liczbą całkowitą.")
        return self.procesor_var.get(), ram, self.karta_var.get()

    def _zaznaczony(self):
        wybrane = self.tabela.selection()
        if not wybrane:
            messagebox.showinfo("Stanowiska", "Najpierw zaznacz stanowisko na liście.")
            return None
        return int(wybrane[0])

    def dodaj(self):
        try:
            self.service.dodaj_stanowisko(self._odczytaj_numer(), *self._odczytaj_parametry())
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.odswiez()

    def zapisz(self):
        numer = self._zaznaczony()
        if numer is None:
            return
        try:
            self.service.edytuj_stanowisko(numer, *self._odczytaj_parametry())
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.odswiez()

    def zmien_status(self):
        numer = self._zaznaczony()
        if numer is None:
            return
        try:
            self.service.przelacz_status(numer)
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.odswiez()
