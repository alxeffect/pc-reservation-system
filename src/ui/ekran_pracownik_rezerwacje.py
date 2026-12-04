"""Ekran pracownika: wszystkie rezerwacje, anulowanie i rezerwacja w imieniu klienta."""
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src import config
from src.models import StatusRezerwacji
from src.ui.formatowanie import grosze_na_zl


class OknoRezerwacjiDlaKlienta(tk.Toplevel):
    """Okno modalne: pracownik rezerwuje stanowisko dla klienta wskazanego numerem telefonu."""

    def __init__(self, rodzic, rezerwacja_service, klient_service, po_zapisie):
        super().__init__(rodzic)
        self.title("Nowa rezerwacja dla klienta")
        self.resizable(False, False)
        self.transient(rodzic.winfo_toplevel())
        self.grab_set()
        self.rezerwacja_service = rezerwacja_service
        self.klient_service = klient_service
        self.po_zapisie = po_zapisie

        ramka = ttk.Frame(self, padding=10)
        ramka.pack()
        self.telefon = self._pole(ramka, 0, "Telefon klienta (9 cyfr):", "")
        self.stanowisko = self._pole(ramka, 1, "Numer stanowiska:", "")
        self.data = self._pole(ramka, 2, "Data (RRRR-MM-DD):", date.today().isoformat())
        self.od = self._pole(ramka, 3, "Od godziny:", str(config.GODZINA_OTWARCIA))
        self.do = self._pole(ramka, 4, "Do godziny:", str(config.GODZINA_OTWARCIA + 2))
        ttk.Button(ramka, text="Zarezerwuj", command=self._zapisz).grid(
            row=5, column=0, columnspan=2, pady=10)

    def _pole(self, ramka, wiersz, etykieta, wartosc):
        ttk.Label(ramka, text=etykieta).grid(row=wiersz, column=0, sticky="w", padx=5, pady=3)
        zmienna = tk.StringVar(value=wartosc)
        ttk.Entry(ramka, textvariable=zmienna, width=20).grid(row=wiersz, column=1, padx=5, pady=3)
        return zmienna

    def _zapisz(self):
        try:
            numer = int(self.stanowisko.get())
            od, do = int(self.od.get()), int(self.do.get())
            data = date.fromisoformat(self.data.get().strip())
        except ValueError:
            messagebox.showerror(
                "Błąd", "Numer stanowiska i godziny muszą być liczbami, "
                        "a data w formacie RRRR-MM-DD.", parent=self)
            return
        try:
            klient = self.klient_service.znajdz_po_telefonie(self.telefon.get())
            r = self.rezerwacja_service.utworz_rezerwacje(klient, numer, data, od, do)
        except ValueError as blad:
            messagebox.showerror("Nie można zarezerwować", str(blad), parent=self)
            return
        messagebox.showinfo(
            "Potwierdzenie rezerwacji",
            f"Rezerwacja nr {r.id} dla {klient.imie} {klient.nazwisko}.\n"
            f"Data: {r.data.isoformat()}, godziny: {r.godzina_od}:00–{r.godzina_do}:00\n"
            f"Stanowisko nr: {r.stanowisko_numer}\n"
            f"Koszt: {grosze_na_zl(r.koszt_grosze)}",
            parent=self)
        self.destroy()
        self.po_zapisie()


class EkranRezerwacjiPracownika(ttk.Frame):
    def __init__(self, rodzic, pracownik_service, rezerwacja_service, klient_service):
        super().__init__(rodzic, padding=10)
        self.pracownik_service = pracownik_service
        self.rezerwacja_service = rezerwacja_service
        self.klient_service = klient_service

        kolumny = ("id", "data", "godziny", "stanowisko", "klient", "koszt", "status")
        self.tabela = ttk.Treeview(self, columns=kolumny, show="headings",
                                   height=12, selectmode="browse")
        for kolumna, naglowek, szerokosc in (
            ("id", "Nr", 50), ("data", "Data", 100), ("godziny", "Godziny", 100),
            ("stanowisko", "Stanowisko", 90), ("klient", "Klient", 250),
            ("koszt", "Koszt", 90), ("status", "Status", 90),
        ):
            self.tabela.heading(kolumna, text=naglowek)
            self.tabela.column(kolumna, width=szerokosc, anchor="center")
        self.tabela.pack(fill="both", expand=True)

        self.info = ttk.Label(self, text="")
        self.info.pack(anchor="w", pady=5)

        przyciski = ttk.Frame(self)
        przyciski.pack(fill="x")
        ttk.Button(przyciski, text="Nowa rezerwacja dla klienta",
                   command=self.nowa).pack(side="left", padx=5)
        ttk.Button(przyciski, text="Anuluj zaznaczoną rezerwację",
                   command=self.anuluj).pack(side="left", padx=5)

    def odswiez(self):
        self.tabela.delete(*self.tabela.get_children())
        klienci = {k.id: k for k in self.klient_service.lista_klientow()}
        rezerwacje = self.pracownik_service.wszystkie_rezerwacje()
        for r in rezerwacje:
            k = klienci.get(r.klient_id)
            opis_klienta = f"{k.imie} {k.nazwisko} ({k.telefon})" if k else "?"
            status = "Aktywna" if r.status == StatusRezerwacji.AKTYWNA else "Anulowana"
            self.tabela.insert("", "end", iid=str(r.id), values=(
                r.id, r.data.isoformat(), f"{r.godzina_od}:00–{r.godzina_do}:00",
                r.stanowisko_numer, opis_klienta, grosze_na_zl(r.koszt_grosze), status))
        self.info.config(text=f"Liczba rezerwacji: {len(rezerwacje)}")

    def nowa(self):
        OknoRezerwacjiDlaKlienta(self, self.rezerwacja_service,
                                 self.klient_service, self.odswiez)

    def anuluj(self):
        wybrane = self.tabela.selection()
        if not wybrane:
            messagebox.showinfo("Anulowanie", "Najpierw zaznacz rezerwację na liście.")
            return
        if not messagebox.askyesno("Anulowanie", "Czy na pewno anulować wybraną rezerwację?"):
            return
        try:
            self.rezerwacja_service.anuluj_jako_pracownik(int(wybrane[0]))
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.odswiez()
