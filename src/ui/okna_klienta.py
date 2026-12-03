"""Okna klienta: logowanie z rejestracją oraz wymuszona zmiana hasła."""
import tkinter as tk
from tkinter import messagebox, ttk


def _pole(ramka, wiersz, etykieta, ukryte=False):
    """Dodaje do ramki etykietę i pole tekstowe, zwraca zmienną z wpisaną wartością."""
    ttk.Label(ramka, text=etykieta).grid(row=wiersz, column=0, sticky="w", padx=5, pady=3)
    zmienna = tk.StringVar()
    ttk.Entry(ramka, textvariable=zmienna, show="*" if ukryte else "",
              width=25).grid(row=wiersz, column=1, padx=5, pady=3)
    return zmienna


class OknoLogowania(tk.Toplevel):
    """Okno z zakładkami Logowanie i Rejestracja. Po sukcesie woła po_zalogowaniu(klient)."""

    def __init__(self, rodzic, konto_service, po_zalogowaniu):
        super().__init__(rodzic)
        self.title("Konto klienta")
        self.resizable(False, False)
        self.transient(rodzic.winfo_toplevel())
        self.grab_set()  # okno modalne: blokuje okno główne, dopóki jest otwarte
        self.konto_service = konto_service
        self.po_zalogowaniu = po_zalogowaniu

        zakladki = ttk.Notebook(self)
        zakladki.pack(padx=10, pady=10)
        zakladki.add(self._formularz_logowania(zakladki), text="Logowanie")
        zakladki.add(self._formularz_rejestracji(zakladki), text="Rejestracja")

    # ----- logowanie -----
    def _formularz_logowania(self, rodzic):
        ramka = ttk.Frame(rodzic, padding=10)
        self.log_telefon = _pole(ramka, 0, "Telefon (9 cyfr):")
        self.log_haslo = _pole(ramka, 1, "Hasło:", ukryte=True)
        ttk.Button(ramka, text="Zaloguj", command=self._zaloguj).grid(
            row=2, column=0, columnspan=2, pady=10)
        return ramka

    def _zaloguj(self):
        try:
            klient = self.konto_service.zaloguj(self.log_telefon.get(), self.log_haslo.get())
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad), parent=self)
            return
        self.destroy()
        self.po_zalogowaniu(klient)

    # ----- rejestracja -----
    def _formularz_rejestracji(self, rodzic):
        ramka = ttk.Frame(rodzic, padding=10)
        self.rej_imie = _pole(ramka, 0, "Imię:")
        self.rej_nazwisko = _pole(ramka, 1, "Nazwisko:")
        self.rej_telefon = _pole(ramka, 2, "Telefon (9 cyfr):")
        self.rej_haslo = _pole(ramka, 3, "Hasło (min. 6 znaków):", ukryte=True)
        self.rej_powtorz = _pole(ramka, 4, "Powtórz hasło:", ukryte=True)
        ttk.Button(ramka, text="Załóż konto", command=self._zarejestruj).grid(
            row=5, column=0, columnspan=2, pady=10)
        return ramka

    def _zarejestruj(self):
        if self.rej_haslo.get() != self.rej_powtorz.get():
            messagebox.showerror("Błąd", "Hasła nie są takie same.", parent=self)
            return
        try:
            klient = self.konto_service.zarejestruj(
                self.rej_imie.get(), self.rej_nazwisko.get(),
                self.rej_telefon.get(), self.rej_haslo.get())
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad), parent=self)
            return
        messagebox.showinfo("Rejestracja", "Konto zostało utworzone. Jesteś zalogowany.",
                            parent=self)
        self.destroy()
        self.po_zalogowaniu(klient)


class OknoZmianyHasla(tk.Toplevel):
    """Wymuszona zmiana hasła tymczasowego. Zamknięcie okna = klient nie zostaje zalogowany."""

    def __init__(self, rodzic, konto_service, klient, po_zmianie):
        super().__init__(rodzic)
        self.title("Zmiana hasła")
        self.resizable(False, False)
        self.transient(rodzic.winfo_toplevel())
        self.grab_set()
        self.konto_service = konto_service
        self.klient = klient
        self.po_zmianie = po_zmianie

        ramka = ttk.Frame(self, padding=10)
        ramka.pack()
        ttk.Label(ramka, text="Logujesz się hasłem tymczasowym.\n"
                              "Ustaw własne hasło, aby kontynuować.").grid(
            row=0, column=0, columnspan=2, pady=5)
        self.nowe = _pole(ramka, 1, "Nowe hasło:", ukryte=True)
        self.powtorz = _pole(ramka, 2, "Powtórz hasło:", ukryte=True)
        ttk.Button(ramka, text="Zmień hasło", command=self._zmien).grid(
            row=3, column=0, columnspan=2, pady=10)

    def _zmien(self):
        if self.nowe.get() != self.powtorz.get():
            messagebox.showerror("Błąd", "Hasła nie są takie same.", parent=self)
            return
        try:
            self.konto_service.zmien_haslo(self.klient, self.nowe.get())
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad), parent=self)
            return
        self.destroy()
        self.po_zmianie(self.klient)
