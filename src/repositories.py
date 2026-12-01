"""Warstwa dostępu do danych: zapytania SQL zamieniające wiersze na obiekty modeli."""
import sqlite3
from datetime import date

from src.models import (
    Cennik, Klient, Pracownik, Rezerwacja, Stanowisko,
    StatusRezerwacji, StatusStanowiska,
)


# ---------- Klienci ----------

def _klient(w: sqlite3.Row) -> Klient:
    return Klient(
        id=w["id"],
        imie=w["imie"],
        nazwisko=w["nazwisko"],
        telefon=w["telefon"],
        haslo_hash=w["haslo_hash"],
        sol=w["sol"],
        wymaga_zmiany_hasla=bool(w["wymaga_zmiany_hasla"]),
    )


def dodaj_klienta(conn: sqlite3.Connection, klient: Klient) -> Klient:
    kursor = conn.execute(
        "INSERT INTO klienci (imie, nazwisko, telefon, haslo_hash, sol, wymaga_zmiany_hasla) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (klient.imie, klient.nazwisko, klient.telefon,
         klient.haslo_hash, klient.sol, int(klient.wymaga_zmiany_hasla)),
    )
    conn.commit()
    klient.id = kursor.lastrowid
    return klient


def znajdz_klienta_po_telefonie(conn: sqlite3.Connection, telefon: str) -> Klient | None:
    w = conn.execute("SELECT * FROM klienci WHERE telefon = ?", (telefon,)).fetchone()
    return _klient(w) if w else None


def znajdz_klienta_po_id(conn: sqlite3.Connection, klient_id: int) -> Klient | None:
    w = conn.execute("SELECT * FROM klienci WHERE id = ?", (klient_id,)).fetchone()
    return _klient(w) if w else None


def lista_klientow(conn: sqlite3.Connection) -> list[Klient]:
    wiersze = conn.execute("SELECT * FROM klienci ORDER BY nazwisko, imie").fetchall()
    return [_klient(w) for w in wiersze]


def zapisz_haslo(conn: sqlite3.Connection, klient_id: int, haslo_hash: str,
                 sol: str, wymaga_zmiany: bool) -> None:
    conn.execute(
        "UPDATE klienci SET haslo_hash = ?, sol = ?, wymaga_zmiany_hasla = ? WHERE id = ?",
        (haslo_hash, sol, int(wymaga_zmiany), klient_id),
    )
    conn.commit()


# ---------- Stanowiska ----------

def _stanowisko(w: sqlite3.Row) -> Stanowisko:
    return Stanowisko(
        numer=w["numer"],
        procesor=w["procesor"],
        ram_gb=w["ram_gb"],
        karta_graficzna=w["karta_graficzna"],
        status=StatusStanowiska(w["status"]),
    )


def lista_stanowisk(conn: sqlite3.Connection) -> list[Stanowisko]:
    wiersze = conn.execute("SELECT * FROM stanowiska ORDER BY numer").fetchall()
    return [_stanowisko(w) for w in wiersze]


def znajdz_stanowisko(conn: sqlite3.Connection, numer: int) -> Stanowisko | None:
    w = conn.execute("SELECT * FROM stanowiska WHERE numer = ?", (numer,)).fetchone()
    return _stanowisko(w) if w else None


def dodaj_stanowisko(conn: sqlite3.Connection, s: Stanowisko) -> None:
    conn.execute(
        "INSERT INTO stanowiska (numer, procesor, ram_gb, karta_graficzna, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (s.numer, s.procesor, s.ram_gb, s.karta_graficzna, s.status.value),
    )
    conn.commit()


def aktualizuj_stanowisko(conn: sqlite3.Connection, s: Stanowisko) -> None:
    conn.execute(
        "UPDATE stanowiska SET procesor = ?, ram_gb = ?, karta_graficzna = ?, status = ? "
        "WHERE numer = ?",
        (s.procesor, s.ram_gb, s.karta_graficzna, s.status.value, s.numer),
    )
    conn.commit()


def wolne_stanowiska(conn: sqlite3.Connection, data: date, od: int, do: int) -> list[Stanowisko]:
    """Stanowiska dostępne (status) i bez aktywnej rezerwacji nakładającej się na [od, do)."""
    wiersze = conn.execute(
        "SELECT * FROM stanowiska "
        "WHERE status = 'DOSTEPNE' AND numer NOT IN ("
        "  SELECT stanowisko_numer FROM rezerwacje "
        "  WHERE data = ? AND status = 'AKTYWNA' AND godzina_od < ? AND ? < godzina_do"
        ") ORDER BY numer",
        (data.isoformat(), do, od),
    ).fetchall()
    return [_stanowisko(w) for w in wiersze]


# ---------- Rezerwacje ----------

def _rezerwacja(w: sqlite3.Row) -> Rezerwacja:
    return Rezerwacja(
        id=w["id"],
        klient_id=w["klient_id"],
        stanowisko_numer=w["stanowisko_numer"],
        data=date.fromisoformat(w["data"]),
        godzina_od=w["godzina_od"],
        godzina_do=w["godzina_do"],
        koszt_grosze=w["koszt_grosze"],
        status=StatusRezerwacji(w["status"]),
    )


def dodaj_rezerwacje(conn: sqlite3.Connection, r: Rezerwacja) -> Rezerwacja:
    kursor = conn.execute(
        "INSERT INTO rezerwacje (klient_id, stanowisko_numer, data, godzina_od, "
        "godzina_do, koszt_grosze, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (r.klient_id, r.stanowisko_numer, r.data.isoformat(), r.godzina_od,
         r.godzina_do, r.koszt_grosze, r.status.value),
    )
    conn.commit()
    r.id = kursor.lastrowid
    return r


def znajdz_rezerwacje(conn: sqlite3.Connection, rezerwacja_id: int) -> Rezerwacja | None:
    w = conn.execute("SELECT * FROM rezerwacje WHERE id = ?", (rezerwacja_id,)).fetchone()
    return _rezerwacja(w) if w else None


def rezerwacje_klienta(conn: sqlite3.Connection, klient_id: int) -> list[Rezerwacja]:
    wiersze = conn.execute(
        "SELECT * FROM rezerwacje WHERE klient_id = ? ORDER BY data, godzina_od",
        (klient_id,),
    ).fetchall()
    return [_rezerwacja(w) for w in wiersze]


def wszystkie_rezerwacje(conn: sqlite3.Connection) -> list[Rezerwacja]:
    wiersze = conn.execute("SELECT * FROM rezerwacje ORDER BY data, godzina_od").fetchall()
    return [_rezerwacja(w) for w in wiersze]


def czy_kolizja(conn: sqlite3.Connection, numer: int, data: date, od: int, do: int) -> bool:
    """Czy istnieje aktywna rezerwacja tego stanowiska nakładająca się na [od, do)."""
    ile = conn.execute(
        "SELECT COUNT(*) FROM rezerwacje "
        "WHERE stanowisko_numer = ? AND data = ? AND status = 'AKTYWNA' "
        "AND godzina_od < ? AND ? < godzina_do",
        (numer, data.isoformat(), do, od),
    ).fetchone()[0]
    return ile > 0


def zapisz_status_rezerwacji(conn: sqlite3.Connection, rezerwacja_id: int,
                             status: StatusRezerwacji) -> None:
    conn.execute("UPDATE rezerwacje SET status = ? WHERE id = ?",
                 (status.value, rezerwacja_id))
    conn.commit()


# ---------- Cennik i pracownik ----------

def pobierz_cennik(conn: sqlite3.Connection) -> Cennik:
    w = conn.execute("SELECT stawka_godzinowa_grosze FROM cennik WHERE id = 1").fetchone()
    return Cennik(stawka_godzinowa_grosze=w["stawka_godzinowa_grosze"])


def zapisz_stawke(conn: sqlite3.Connection, stawka_grosze: int) -> None:
    conn.execute("UPDATE cennik SET stawka_godzinowa_grosze = ? WHERE id = 1",
                 (stawka_grosze,))
    conn.commit()


def pobierz_pracownika(conn: sqlite3.Connection) -> Pracownik:
    w = conn.execute("SELECT pin_hash, sol FROM pracownik WHERE id = 1").fetchone()
    return Pracownik(pin_hash=w["pin_hash"], sol=w["sol"])


if __name__ == "__main__":
    from src import database

    polaczenie = database.polacz(":memory:")
    database.inicjalizuj(polaczenie)
    print("Stanowiska:", len(lista_stanowisk(polaczenie)))
    k = dodaj_klienta(polaczenie, Klient(0, "Jan", "Kowalski", "123456789"))
    dodaj_rezerwacje(polaczenie, Rezerwacja(0, k.id, 1, date(2030, 1, 1), 14, 16, 2000))
    wolne = wolne_stanowiska(polaczenie, date(2030, 1, 1), 15, 17)
    print("Wolne 15-17:", [s.numer for s in wolne])

