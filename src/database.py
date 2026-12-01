"""Połączenie z bazą SQLite, tworzenie tabel i dane początkowe."""
import sqlite3

from src import config, security

SCHEMAT = """
CREATE TABLE IF NOT EXISTS klienci (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    imie TEXT NOT NULL,
    nazwisko TEXT NOT NULL,
    telefon TEXT NOT NULL UNIQUE,
    haslo_hash TEXT,
    sol TEXT,
    wymaga_zmiany_hasla INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS stanowiska (
    numer INTEGER PRIMARY KEY,
    procesor TEXT NOT NULL,
    ram_gb INTEGER NOT NULL,
    karta_graficzna TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'DOSTEPNE'
        CHECK (status IN ('DOSTEPNE', 'NIEDOSTEPNE'))
);

CREATE TABLE IF NOT EXISTS rezerwacje (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    klient_id INTEGER NOT NULL REFERENCES klienci(id),
    stanowisko_numer INTEGER NOT NULL REFERENCES stanowiska(numer),
    data TEXT NOT NULL,
    godzina_od INTEGER NOT NULL,
    godzina_do INTEGER NOT NULL,
    koszt_grosze INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'AKTYWNA'
        CHECK (status IN ('AKTYWNA', 'ANULOWANA'))
);

CREATE TABLE IF NOT EXISTS cennik (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    stawka_godzinowa_grosze INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS pracownik (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    pin_hash TEXT NOT NULL,
    sol TEXT NOT NULL
);
"""

STANOWISKA_PRZYKLADOWE = [
    (1, "Intel Core i3", 8, "Zintegrowana", "DOSTEPNE"),
    (2, "Intel Core i3", 8, "Zintegrowana", "DOSTEPNE"),
    (3, "Intel Core i5", 16, "GTX 1650", "DOSTEPNE"),
    (4, "Intel Core i5", 16, "GTX 1650", "DOSTEPNE"),
    (5, "Intel Core i7", 32, "RTX 3060", "DOSTEPNE"),
    (6, "Intel Core i7", 32, "RTX 3060", "DOSTEPNE"),
]


def polacz(db_path=config.DB_PATH) -> sqlite3.Connection:
    """Otwiera połączenie z bazą (plik zostanie utworzony, jeśli nie istnieje)."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _tabela_pusta(conn: sqlite3.Connection, tabela: str) -> bool:
    return conn.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0] == 0


def inicjalizuj(conn: sqlite3.Connection) -> None:
    """Tworzy tabele i wstawia dane początkowe (tylko jeśli tabele są puste)."""
    conn.executescript(SCHEMAT)

    if _tabela_pusta(conn, "cennik"):
        conn.execute(
            "INSERT INTO cennik (id, stawka_godzinowa_grosze) VALUES (1, ?)",
            (config.DOMYSLNA_STAWKA_GROSZE,),
        )
    if _tabela_pusta(conn, "pracownik"):
        sol = security.wygeneruj_sol()
        conn.execute(
            "INSERT INTO pracownik (id, pin_hash, sol) VALUES (1, ?, ?)",
            (security.hashuj(config.DOMYSLNY_PIN, sol), sol),
        )
    if _tabela_pusta(conn, "stanowiska"):
        conn.executemany(
            "INSERT INTO stanowiska (numer, procesor, ram_gb, karta_graficzna, status) "
            "VALUES (?, ?, ?, ?, ?)",
            STANOWISKA_PRZYKLADOWE,
        )
    conn.commit()


if __name__ == "__main__":
    polaczenie = polacz()
    inicjalizuj(polaczenie)
    for nazwa in ("klienci", "stanowiska", "rezerwacje", "cennik", "pracownik"):
        ile = polaczenie.execute(f"SELECT COUNT(*) FROM {nazwa}").fetchone()[0]
        print(f"{nazwa}: {ile}")
    polaczenie.close()
