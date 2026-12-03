"""Logika pracownika (administratora): PIN, stanowiska, cennik, wszystkie rezerwacje."""
import sqlite3

from src import repositories
from src.models import Rezerwacja, Stanowisko, StatusStanowiska


def _waliduj_parametry(procesor: str, ram_gb: int, karta: str) -> None:
    if not procesor.strip() or not karta.strip():
        raise ValueError("Procesor i karta graficzna są wymagane.")
    if ram_gb <= 0:
        raise ValueError("RAM musi być dodatnią liczbą.")


class PracownikService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    # ----- PIN -----

    def zaloguj(self, pin: str) -> bool:
        return repositories.pobierz_pracownika(self.conn).sprawdz_pin(pin)

    # ----- stanowiska -----

    def lista_stanowisk(self) -> list[Stanowisko]:
        return repositories.lista_stanowisk(self.conn)

    def _pobierz(self, numer: int) -> Stanowisko:
        stanowisko = repositories.znajdz_stanowisko(self.conn, numer)
        if stanowisko is None:
            raise ValueError("Nie ma takiego stanowiska.")
        return stanowisko

    def dodaj_stanowisko(self, numer: int, procesor: str, ram_gb: int, karta: str) -> Stanowisko:
        if numer <= 0:
            raise ValueError("Numer stanowiska musi być dodatni.")
        _waliduj_parametry(procesor, ram_gb, karta)
        if repositories.znajdz_stanowisko(self.conn, numer) is not None:
            raise ValueError("Stanowisko o takim numerze już istnieje.")
        stanowisko = Stanowisko(numer, procesor.strip(), ram_gb, karta.strip())
        repositories.dodaj_stanowisko(self.conn, stanowisko)
        return stanowisko

    def edytuj_stanowisko(self, numer: int, procesor: str, ram_gb: int, karta: str) -> None:
        stanowisko = self._pobierz(numer)
        _waliduj_parametry(procesor, ram_gb, karta)
        stanowisko.procesor, stanowisko.ram_gb = procesor.strip(), ram_gb
        stanowisko.karta_graficzna = karta.strip()
        repositories.aktualizuj_stanowisko(self.conn, stanowisko)

    def przelacz_status(self, numer: int) -> Stanowisko:
        """Dostępne <-> niedostępne. Istniejące rezerwacje zostają bez zmian."""
        stanowisko = self._pobierz(numer)
        if stanowisko.czy_dostepne():
            stanowisko.status = StatusStanowiska.NIEDOSTEPNE
        else:
            stanowisko.status = StatusStanowiska.DOSTEPNE
        repositories.aktualizuj_stanowisko(self.conn, stanowisko)
        return stanowisko

    # ----- cennik -----

    def pobierz_stawke(self) -> int:
        return repositories.pobierz_cennik(self.conn).stawka_godzinowa_grosze

    def ustaw_stawke(self, grosze: int) -> None:
        if grosze <= 0:
            raise ValueError("Stawka musi być większa od zera.")
        repositories.zapisz_stawke(self.conn, grosze)

    # ----- rezerwacje -----

    def wszystkie_rezerwacje(self) -> list[Rezerwacja]:
        return repositories.wszystkie_rezerwacje(self.conn)