"""Logika klientów po stronie pracownika: tworzenie kont, lista, reset hasła."""
import sqlite3

from src import repositories, security
from src.models import Klient
from src.services.konto_service import waliduj_telefon


class KlientService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def dodaj_klienta(self, imie: str, nazwisko: str, telefon: str) -> tuple[Klient, str]:
        """Tworzy konto z hasłem tymczasowym. Zwraca (klient, hasło_tymczasowe)."""
        imie, nazwisko, telefon = imie.strip(), nazwisko.strip(), telefon.strip()
        if not imie or not nazwisko:
            raise ValueError("Imię i nazwisko są wymagane.")
        waliduj_telefon(telefon)
        if repositories.znajdz_klienta_po_telefonie(self.conn, telefon):
            raise ValueError("Klient z takim numerem telefonu już istnieje.")

        haslo = security.wygeneruj_haslo_tymczasowe()
        sol = security.wygeneruj_sol()
        klient = Klient(0, imie, nazwisko, telefon, security.hashuj(haslo, sol), sol, True)
        return repositories.dodaj_klienta(self.conn, klient), haslo

    def lista_klientow(self) -> list[Klient]:
        return repositories.lista_klientow(self.conn)

    def znajdz_po_telefonie(self, telefon: str) -> Klient:
        klient = repositories.znajdz_klienta_po_telefonie(self.conn, telefon.strip())
        if klient is None:
            raise ValueError("Nie znaleziono klienta o takim numerze telefonu. "
                             "Najpierw dodaj go w zakładce Klienci.")
        return klient

    def resetuj_haslo(self, klient_id: int) -> str:
        """Ustawia nowe hasło tymczasowe (klient musi je zmienić przy logowaniu)."""
        klient = repositories.znajdz_klienta_po_id(self.conn, klient_id)
        if klient is None:
            raise ValueError("Nie znaleziono klienta.")
        haslo = security.wygeneruj_haslo_tymczasowe()
        sol = security.wygeneruj_sol()
        repositories.zapisz_haslo(self.conn, klient.id, security.hashuj(haslo, sol), sol, True)
        return haslo