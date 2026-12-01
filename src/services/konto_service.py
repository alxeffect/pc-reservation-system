"""Logika kont klientów: rejestracja, logowanie, zmiana hasła."""
import re
import sqlite3

from src import config, repositories, security
from src.models import Klient


def waliduj_telefon(telefon: str) -> None:
    if not re.fullmatch(r"\d{9}", telefon):
        raise ValueError("Numer telefonu musi składać się z 9 cyfr.")


def waliduj_haslo(haslo: str) -> None:
    if len(haslo) < config.MIN_DLUGOSC_HASLA:
        raise ValueError(f"Hasło musi mieć co najmniej {config.MIN_DLUGOSC_HASLA} znaków.")


class KontoService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def zarejestruj(self, imie: str, nazwisko: str, telefon: str, haslo: str) -> Klient:
        imie, nazwisko, telefon = imie.strip(), nazwisko.strip(), telefon.strip()
        if not imie or not nazwisko:
            raise ValueError("Imię i nazwisko są wymagane.")
        waliduj_telefon(telefon)
        waliduj_haslo(haslo)
        if repositories.znajdz_klienta_po_telefonie(self.conn, telefon):
            raise ValueError("Ten numer telefonu jest już zarejestrowany. Zgłoś się do pracownika.")

        sol = security.wygeneruj_sol()
        klient = Klient(0, imie, nazwisko, telefon, security.hashuj(haslo, sol), sol, False)
        return repositories.dodaj_klienta(self.conn, klient)

    def zaloguj(self, telefon: str, haslo: str) -> Klient:
        klient = repositories.znajdz_klienta_po_telefonie(self.conn, telefon.strip())
        # Ten sam komunikat dla złego numeru i złego hasła (nie zdradzamy, które jest błędne)
        if klient is None or not klient.sprawdz_haslo(haslo):
            raise ValueError("Nieprawidłowy numer telefonu lub hasło.")
        return klient

    def zmien_haslo(self, klient: Klient, nowe_haslo: str) -> None:
        waliduj_haslo(nowe_haslo)
        sol = security.wygeneruj_sol()
        haslo_hash = security.hashuj(nowe_haslo, sol)
        repositories.zapisz_haslo(self.conn, klient.id, haslo_hash, sol, False)
        klient.haslo_hash, klient.sol, klient.wymaga_zmiany_hasla = haslo_hash, sol, False