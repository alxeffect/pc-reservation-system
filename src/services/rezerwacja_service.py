"""Logika rezerwacji. W tym etapie: lista stanowisk i wyszukiwanie wolnych."""
import sqlite3
from datetime import date, datetime

from src import config, repositories
from src.models import Stanowisko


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

    def lista_stanowisk(self) -> list[Stanowisko]:
        return repositories.lista_stanowisk(self.conn)

    def znajdz_wolne_stanowiska(self, data: date, od: int, do: int) -> list[Stanowisko]:
        waliduj_termin(data, od, do)
        return repositories.wolne_stanowiska(self.conn, data, od, do)