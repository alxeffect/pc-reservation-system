"""Ekran pracownika: lista klientów, tworzenie kont i reset hasła."""
import tkinter as tk
from tkinter import messagebox, ttk


class EkranKlientowPracownika(ttk.Frame):
    def __init__(self, rodzic, klient_service):
        super().__init__(rodzic, padding=10)
        self.service = klient_service

        kolumny = ("imie", "nazwisko", "telefon", "haslo")
        self.tabela = ttk.Treeview(self, columns=kolumny, show="headings",
                                   height=10, selectmode="browse")
        for kolumna, naglowek, szerokosc in (
            ("imie", "Imię", 150), ("nazwisko", "Nazwisko", 180),
            ("telefon", "Telefon", 120), ("haslo", "Wymaga zmiany hasła", 160),
        ):
            self.tabela.heading(kolumna, text=naglowek)
            self.tabela.column(kolumna, width=szerokosc, anchor="center")
        self.tabela.pack(fill="both", expand=True)

        ttk.Button(self, text="Resetuj hasło zaznaczonego klienta",
                   command=self.resetuj).pack(anchor="e", pady=5)

        formularz = ttk.LabelFrame(self, text="Nowy klient", padding=10)
        formularz.pack(fill="x", pady=5)
        self.imie_var = tk.StringVar()
        self.nazwisko_var = tk.StringVar()
        self.telefon_var = tk.StringVar()
        for kolumna, (etykieta, zmienna) in enumerate((
            ("Imię:", self.imie_var), ("Nazwisko:", self.nazwisko_var),
            ("Telefon (9 cyfr):", self.telefon_var),
        )):
            ttk.Label(formularz, text=etykieta).grid(row=0, column=2 * kolumna, padx=5)
            ttk.Entry(formularz, textvariable=zmienna, width=16).grid(
                row=0, column=2 * kolumna + 1)
        ttk.Button(formularz, text="Dodaj klienta (hasło tymczasowe)",
                   command=self.dodaj).grid(row=0, column=6, padx=10)

    def odswiez(self):
        self.tabela.delete(*self.tabela.get_children())
        for k in self.service.lista_klientow():
            self.tabela.insert("", "end", iid=str(k.id), values=(
                k.imie, k.nazwisko, k.telefon, "Tak" if k.wymaga_zmiany_hasla else "Nie"))

    def dodaj(self):
        try:
            klient, haslo = self.service.dodaj_klienta(
                self.imie_var.get(), self.nazwisko_var.get(), self.telefon_var.get())
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        for zmienna in (self.imie_var, self.nazwisko_var, self.telefon_var):
            zmienna.set("")
        self.odswiez()
        self._pokaz_haslo(klient, haslo)

    def resetuj(self):
        wybrane = self.tabela.selection()
        if not wybrane:
            messagebox.showinfo("Klienci", "Najpierw zaznacz klienta na liście.")
            return
        if not messagebox.askyesno("Reset hasła", "Czy na pewno zresetować hasło tego klienta?"):
            return
        try:
            haslo = self.service.resetuj_haslo(int(wybrane[0]))
        except ValueError as blad:
            messagebox.showerror("Błąd", str(blad))
            return
        self.odswiez()
        imie, nazwisko, telefon, _ = self.tabela.item(wybrane[0], "values")
        messagebox.showinfo(
            "Nowe hasło tymczasowe",
            f"Klient: {imie} {nazwisko} ({telefon})\n\nHasło tymczasowe: {haslo}\n\n"
            "Przekaż je klientowi. Hasło nie będzie wyświetlone ponownie, "
            "a klient zmieni je przy pierwszym logowaniu.")

    def _pokaz_haslo(self, klient, haslo):
        messagebox.showinfo(
            "Konto utworzone",
            f"Klient: {klient.imie} {klient.nazwisko} ({klient.telefon})\n\n"
            f"Hasło tymczasowe: {haslo}\n\n"
            "Przekaż je klientowi. Hasło nie będzie wyświetlone ponownie, "
            "a klient zmieni je przy pierwszym logowaniu.")
