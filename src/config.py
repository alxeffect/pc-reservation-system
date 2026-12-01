"""Stałe konfiguracyjne dla aplikacji."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "rezerwacje.db"

# Godziny otwarcia (rezerwacje tylko w tym danym przedziale)
GODZINA_OTWARCIA = 10
GODZINA_ZAMKNIECIA = 22

# Kwoty podawane w groszach (liczby całkowite), na przykład 1000 groszy = 10,00 zł
DOMYSLNA_STAWKA_GROSZE = 1000

# Wartość startowa PIN-u, która trafia do bazy tylko jako skrót z solą.
DOMYSLNY_PIN = "1234"

MIN_DLUGOSC_HASLA = 6