"""Modele danych."""
from dataclasses import dataclass
from datetime import date
from enum import Enum

from src import security


class StatusStanowiska(Enum):
    DOSTEPNE = "DOSTEPNE"
    NIEDOSTEPNE = "NIEDOSTEPNE"


class StatusRezerwacji(Enum):
    AKTYWNA = "AKTYWNA"
    ANULOWANA = "ANULOWANA"


@dataclass
class Klient:
    id: int
    imie: str
    nazwisko: str
    telefon: str
    haslo_hash: str | None = None
    sol: str | None = None
    wymaga_zmiany_hasla: bool = False

    def sprawdz_haslo(self, haslo: str) -> bool:
        if self.haslo_hash is None or self.sol is None:
            return False
        return security.sprawdz(haslo, self.sol, self.haslo_hash)


@dataclass
class Stanowisko:
    numer: int
    procesor: str
    ram_gb: int
    karta_graficzna: str
    status: StatusStanowiska = StatusStanowiska.DOSTEPNE

    def czy_dostepne(self) -> bool:
        return self.status == StatusStanowiska.DOSTEPNE


@dataclass
class Rezerwacja:
    id: int
    klient_id: int
    stanowisko_numer: int
    data: date
    godzina_od: int
    godzina_do: int
    koszt_grosze: int
    status: StatusRezerwacji = StatusRezerwacji.AKTYWNA

    def liczba_godzin(self) -> int:
        return self.godzina_do - self.godzina_od

    def naklada(self, inna: "Rezerwacja") -> bool:
        return (
            self.stanowisko_numer == inna.stanowisko_numer
            and self.data == inna.data
            and self.godzina_od < inna.godzina_do
            and inna.godzina_od < self.godzina_do
        )

    def anuluj(self) -> None:
        self.status = StatusRezerwacji.ANULOWANA


@dataclass
class Cennik:
    stawka_godzinowa_grosze: int

    def oblicz_koszt(self, godziny: int) -> int:
        return godziny * self.stawka_godzinowa_grosze


@dataclass
class Pracownik:
    pin_hash: str
    sol: str

    def sprawdz_pin(self, pin: str) -> bool:
        return security.sprawdz(pin, self.sol, self.pin_hash)