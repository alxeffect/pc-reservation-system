"""Testy logiki rezerwacji (baza w pamięci, nie dotyka pliku rezerwacje.db)."""
import unittest
from datetime import date, timedelta

from src import database, repositories
from src.models import StatusStanowiska
from src.services.konto_service import KontoService
from src.services.rezerwacja_service import RezerwacjaService

JUTRO = date.today() + timedelta(days=1)


class TestRezerwacjaService(unittest.TestCase):
    def setUp(self):
        # Przed każdym testem: nowa, czysta baza w pamięci
        self.conn = database.polacz(":memory:")
        database.inicjalizuj(self.conn)
        konta = KontoService(self.conn)
        self.jan = konta.zarejestruj("Jan", "Kowalski", "111111111", "haslo123")
        self.anna = konta.zarejestruj("Anna", "Nowak", "222222222", "haslo123")
        self.service = RezerwacjaService(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_koszt_rezerwacji(self):
        r = self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        self.assertEqual(r.koszt_grosze, 2000)  # 2 h * 10,00 zł

    def test_nakladajaca_sie_rezerwacja_jest_odrzucona(self):
        self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 17, 19)
        with self.assertRaises(ValueError):
            self.service.utworz_rezerwacje(self.anna, 1, JUTRO, 18, 20)

    def test_rezerwacja_tuz_po_poprzedniej_jest_poprawna(self):
        self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        r = self.service.utworz_rezerwacje(self.anna, 1, JUTRO, 16, 18)
        self.assertEqual(r.godzina_od, 16)

    def test_inne_stanowisko_w_tym_samym_terminie_jest_poprawne(self):
        self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        r = self.service.utworz_rezerwacje(self.anna, 2, JUTRO, 14, 16)
        self.assertEqual(r.stanowisko_numer, 2)

    def test_niedostepne_stanowisko_nie_moze_byc_zarezerwowane(self):
        s = repositories.znajdz_stanowisko(self.conn, 2)
        s.status = StatusStanowiska.NIEDOSTEPNE
        repositories.aktualizuj_stanowisko(self.conn, s)
        with self.assertRaises(ValueError):
            self.service.utworz_rezerwacje(self.jan, 2, JUTRO, 14, 16)

    def test_anulowana_rezerwacja_nie_blokuje_stanowiska(self):
        r = self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        self.service.anuluj_rezerwacje(r.id, self.jan)
        nowa = self.service.utworz_rezerwacje(self.anna, 1, JUTRO, 14, 16)
        self.assertEqual(nowa.stanowisko_numer, 1)

    def test_klient_nie_moze_anulowac_cudzej_rezerwacji(self):
        r = self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        with self.assertRaises(ValueError):
            self.service.anuluj_rezerwacje(r.id, self.anna)

    def test_wolne_stanowiska_pomijaja_zajete(self):
        self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        wolne = self.service.znajdz_wolne_stanowiska(JUTRO, 15, 17)
        self.assertEqual([s.numer for s in wolne], [2, 3, 4, 5, 6])

    def test_termin_w_przeszlosci_jest_odrzucony(self):
        wczoraj = date.today() - timedelta(days=1)
        with self.assertRaises(ValueError):
            self.service.utworz_rezerwacje(self.jan, 1, wczoraj, 14, 16)

    def test_termin_poza_godzinami_otwarcia_jest_odrzucony(self):
        with self.assertRaises(ValueError):
            self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 8, 10)

    def test_klient_widzi_tylko_swoje_rezerwacje(self):
        self.service.utworz_rezerwacje(self.jan, 1, JUTRO, 14, 16)
        self.service.utworz_rezerwacje(self.anna, 2, JUTRO, 14, 16)
        lista = self.service.rezerwacje_klienta(self.jan)
        self.assertEqual(len(lista), 1)
        self.assertEqual(lista[0].klient_id, self.jan.id)


if __name__ == "__main__":
    unittest.main()