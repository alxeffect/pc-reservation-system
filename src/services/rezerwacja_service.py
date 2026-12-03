"""Logika rezerwacji: wolne stanowiska, tworzenie i anulowanie rezerwacji."""
import sqlite3
from datetime import date, datetime

from src import config, repositories
from src.models import Klient, Rezerwacja, Stanowisko


def waliduj_termin(data: date, od: int, do: int, teraz: datetime | None = None) -> None:
    teraz = teraz or datetime.now()
    if od >= do:
        raise ValueError("Godzina zakończenia musi być późniejsza niż godzina rozpoczęcia.")
    if od < config.GODZINA_OTWARCIA or do > config.GODZINA_ZAMKNIECIA:
        raise ValueError(
            f"Rezerwacje są możliwe w godzinach {config.GODZINA_OTWARCIA}:00 "
            f"– {config.GODZINA_ZAMKNIECIA}:00."
        )
    if data < teraz.date() or (data == teraz.date() and od < teraz.hour):
        raise ValueError("Termin nie może rozpoczynać się w przeszłości.")


class RezerwacjaService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    # ----- stanowiska i koszt -----

    def lista_stanowisk(self) -> list[Stanowisko]:
        return repositories.lista_stanowisk(self.conn)

    def znajdz_wolne_stanowiska(self, data: date, od: int, do: int) -> list[Stanowisko]:
        waliduj_termin(data, od, do)
        return repositories.wolne_stanowiska(self.conn, data, od, do)

    def oblicz_koszt(self, od: int, do: int) -> int:
        """Koszt w groszach = liczba godzin * stawka z cennika."""
        cennik = repositories.pobierz_cennik(self.conn)
        return cennik.oblicz_koszt(do - od)

    # ----- tworzenie rezerwacji -----

    def utworz_rezerwacje(self, klient: Klient, numer_stanowiska: int,
                          data: date, od: int, do: int) -> Rezerwacja:
        waliduj_termin(data, od, do)

        stanowisko = repositories.znajdz_stanowisko(self.conn, numer_stanowiska)
        if stanowisko is None:
            raise ValueError("Nie ma takiego stanowiska.")
        if not stanowisko.czy_dostepne():
            raise ValueError("To stanowisko jest niedostępne (np. awaria).")
        if repositories.czy_kolizja(self.conn, numer_stanowiska, data, od, do):
            raise ValueError("To stanowisko jest już zarezerwowane w wybranym terminie.")

        koszt = self.oblicz_koszt(od, do)
        rezerwacja = Rezerwacja(0, klient.id, numer_stanowiska, data, od, do, koszt)
        return repositories.dodaj_rezerwacje(self.conn, rezerwacja)

    # ----- przeglądanie i anulowanie -----

    def rezerwacje_klienta(self, klient: Klient) -> list[Rezerwacja]:
        return repositories.rezerwacje_klienta(self.conn, klient.id)

    def anuluj_rezerwacje(self, rezerwacja_id: int, klient: Klient) -> None:
        """Klient może anulować tylko własną rezerwację."""
        rezerwacja = repositories.znajdz_rezerwacje(self.conn, rezerwacja_id)
        # Ten sam komunikat dla "nie istnieje" i "cudza" (nie zdradzamy cudzych danych)
        if rezerwacja is None or rezerwacja.klient_id != klient.id:
            raise ValueError("Nie znaleziono takiej rezerwacji.")
        self._anuluj(rezerwacja)

    def anuluj_jako_pracownik(self, rezerwacja_id: int) -> None:
        """Pracownik (administrator) może anulować dowolną rezerwację."""
        rezerwacja = repositories.znajdz_rezerwacje(self.conn, rezerwacja_id)
        if rezerwacja is None:
            raise ValueError("Nie znaleziono takiej rezerwacji.")
        self._anuluj(rezerwacja)

    def _anuluj(self, rezerwacja: Rezerwacja) -> None:
        if rezerwacja.status.value == "ANULOWANA":
            raise ValueError("Ta rezerwacja jest już anulowana.")
        rezerwacja.anuluj()
        repositories.zapisz_status_rezerwacji(self.conn, rezerwacja.id, rezerwacja.status)