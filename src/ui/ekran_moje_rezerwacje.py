"""Ekran listy i anulowania własnych rezerwacji klienta."""
from tkinter import messagebox, ttk

from src.models import StatusRezerwacji
from src.ui.formatowanie import grosze_na_zl


class EkranMoichRezerwacji(ttk.Frame):
    def __init__(self, rodzic, rezerwacja_service, pobierz_klienta):
        super().__init__(rodzic, padding=10)
        self.service = rezerwacja_service
        self.pobierz_klienta = pobierz_klienta

        kolumny = ("id", "data", "godziny", "stanowisko", "koszt", "status")
        self.tabela = ttk.Treeview(self, columns=kolumny, show="headings",
                                   height=12, selectmode="browse")
        for kolumna, naglowek, szerokosc in (
            ("id", "Nr", 60), ("data", "Data", 110), ("godziny", "Godziny", 110),
            ("stanowisko", "Stanowisko", 100), ("koszt", "Koszt", 100),
            ("status", "Status", 110),
        ):
            self.tabela.heading(kolumna, text=naglowek)
            self.tabela.column(kolumna, width=szerokosc, anchor="center")
        self.tabela.pack(fill="both", expand=True)

        self.info = ttk.Label(self, text="")
        self.info.pack(anchor="w", pady=5)

        ttk.Button(self, text="Anuluj zaznaczoną rezerwację",
                   command=self.anuluj).pack(anchor="e")

    def odswiez(self):
        self.tabela.delete(*self.tabela.get_children())
        klient = self.pobierz_klienta()
        if klient is None:
            self.info.config(text="Zaloguj się, aby zobaczyć swoje rezerwacje.")
            return
        rezerwacje = self.service.rezerwacje_klienta(klient)
        for r in rezerwacje:
            status = "Aktywna" if r.status == StatusRezerwacji.AKTYWNA else "Anulowana"
            self.tabela.insert("", "end", iid=str(r.id), values=(
                r.id, r.data.isoformat(), f"{r.godzina_od}:00–{r.godzina_do}:00",
                r.stanowisko_numer, grosze_na_zl(r.koszt_grosze), status))
        self.info.config(text=f"Liczba rezerwacji: {len(rezerwacje)}")

    def anuluj(self):
        klient = self.pobierz_klienta()
        if klient is None:
            messagebox.showinfo("Logowanie", "Zaloguj się, aby zarządzać rezerwacjami.")
            return
        wybrane = self.tabela.selection()
        if not wybrane:
            messagebox.showinfo("Anulowanie", "Najpierw zaznacz rezerwację na liście.")
            return
        if not messagebox.askyesno("Anulowanie", "Czy na pewno anulować wybraną rezerwację?"):
            return
        try:
            self.service.anuluj_rezerwacje(int(wybrane[0]), klient)
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.odswiez()
