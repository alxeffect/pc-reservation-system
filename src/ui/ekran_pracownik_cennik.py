"""Ekran pracownika: podgląd i zmiana stawki godzinowej."""
import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk

from src.ui.formatowanie import grosze_na_zl


def zl_na_grosze(tekst: str) -> int:
    """Zamienia np. '12,50' na 1250 groszy. Zgłasza ValueError przy błędnym zapisie."""
    try:
        kwota = Decimal(tekst.strip().replace(",", "."))
    except InvalidOperation:
        raise ValueError("Podaj kwotę, np. 10,50.")
    grosze = kwota * 100
    if not kwota.is_finite() or grosze != grosze.to_integral_value():
        raise ValueError("Podaj kwotę z najwyżej dwoma miejscami po przecinku, np. 10,50.")
    return int(grosze)


class EkranCennika(ttk.Frame):
    def __init__(self, rodzic, pracownik_service):
        super().__init__(rodzic, padding=20)
        self.service = pracownik_service

        self.aktualna = ttk.Label(self, text="", font=("TkDefaultFont", 12, "bold"))
        self.aktualna.pack(anchor="w", pady=(0, 15))

        wiersz = ttk.Frame(self)
        wiersz.pack(anchor="w")
        ttk.Label(wiersz, text="Nowa stawka za godzinę (zł):").pack(side="left", padx=5)
        self.nowa_var = tk.StringVar()
        ttk.Entry(wiersz, textvariable=self.nowa_var, width=10).pack(side="left")
        ttk.Button(wiersz, text="Zapisz stawkę", command=self.zapisz).pack(side="left", padx=10)

        ttk.Label(self, text="Zmiana dotyczy tylko nowych rezerwacji. "
                             "Koszt istniejących rezerwacji pozostaje bez zmian.").pack(
            anchor="w", pady=15)

    def odswiez(self):
        stawka = grosze_na_zl(self.service.pobierz_stawke())
        self.aktualna.config(text=f"Aktualna stawka: {stawka} za godzinę")

    def zapisz(self):
        try:
            self.service.ustaw_stawke(zl_na_grosze(self.nowa_var.get()))
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.nowa_var.set("")
        self.odswiez()
        messagebox.showinfo("Cennik", "Stawka została zmieniona.")
