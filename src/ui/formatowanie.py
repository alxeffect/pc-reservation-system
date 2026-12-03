"""Pomocnicze funkcje formatowania wyświetlanych danych."""


def grosze_na_zl(grosze: int) -> str:
    """Zamienia grosze na tekst, np. 2050 -> '20,50 zł'."""
    return f"{grosze // 100},{grosze % 100:02d} zł"
