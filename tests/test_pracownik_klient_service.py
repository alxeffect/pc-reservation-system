"""Testy logiki pracownika i klientów (baza w pamięci)."""
import unittest
from datetime import date, timedelta

from src import config, database, repositories
from src.models import StatusRezerwacji, StatusStanowiska
from src.services.klient_service import KlientService
from src.services.konto_service import KontoService
from src.services.pracownik_service import PracownikService
from src.services.rezerwacja_service import RezerwacjaService

JUTRO = date.today() + timedelta(days=1)


class TestPracownikIKlient(unittest.TestCase):
    def setUp(self):
        self.conn = database.polacz(":memory:")
        database.inicjalizuj(self.conn)
        self.pracownik = PracownikService(self.conn)
        self.klienci = KlientService(self.conn)
        self.konta = KontoService(self.conn)
        self.rezerwacje = RezerwacjaService(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_poprawny_pin(self):
        self.assertTrue(self.pracownik.zaloguj(config.DOMYSLNY_PIN))

    def test_bledny_pin(self):
        self.assertFalse(self.pracownik.zaloguj("0000"))

    def test_nowy_klient_dostaje_haslo_tymczasowe(self):
        klient, haslo = self.klienci.dodaj_klienta("Jan", "Kowalski", "111111111")
        self.assertTrue(klient.wymaga_zmiany_hasla)
        zalogowany = self.konta.zaloguj("111111111", haslo)
        self.assertTrue(zalogowany.wymaga_zmiany_hasla)

    def test_zmiana_hasla_zdejmuje_wymog_zmiany(self):
        _, haslo = self.klienci.dodaj_klienta("Jan", "Kowalski", "111111111")
        zalogowany = self.konta.zaloguj("111111111", haslo)
        self.konta.zmien_haslo(zalogowany, "noweHaslo1")
        ponownie = self.konta.zaloguj("111111111", "noweHaslo1")
        self.assertFalse(ponownie.wymaga_zmiany_hasla)

    def test_duplikat_numeru_telefonu_jest_odrzucony(self):
        self.klienci.dodaj_klienta("Jan", "Kowalski", "111111111")
        with self.assertRaises(ValueError):
            self.klienci.dodaj_klienta("Anna", "Nowak", "111111111")

    def test_niepoprawny_telefon_jest_odrzucony(self):
        with self.assertRaises(ValueError):
            self.klienci.dodaj_klienta("Jan", "Kowalski", "12ab")

    def test_reset_hasla_ustawia_nowe_haslo_tymczasowe(self):
        klient = self.konta.zarejestruj("Anna", "Nowak", "222222222", "stareHaslo1")
        nowe = self.klienci.resetuj_haslo(klient.id)
        with self.assertRaises(ValueError):
            self.konta.zaloguj("222222222", "stareHaslo1")
        self.assertTrue(self.konta.zaloguj("222222222", nowe).wymaga_zmiany_hasla)

    def test_dodanie_stanowiska(self):
        self.pracownik.dodaj_stanowisko(7, "Intel Core i9", 64, "RTX 4080")
        self.assertEqual(len(self.pracownik.lista_stanowisk()), 7)

    def test_duplikat_numeru_stanowiska_jest_odrzucony(self):
        with self.assertRaises(ValueError):
            self.pracownik.dodaj_stanowisko(1, "Intel Core i9", 64, "RTX 4080")

    def test_edycja_stanowiska(self):
        self.pracownik.edytuj_stanowisko(1, "AMD Ryzen 5", 16, "RX 580")
        s = repositories.znajdz_stanowisko(self.conn, 1)
        self.assertEqual((s.procesor, s.ram_gb, s.karta_graficzna), ("AMD Ryzen 5", 16, "RX 580"))

    def test_przelaczenie_statusu_blokuje_i_odblokowuje_rezerwacje(self):
        klient = self.konta.zarejestruj("Jan", "Kowalski", "111111111", "haslo123")
        s = self.pracownik.przelacz_status(3)
        self.assertEqual(s.status, StatusStanowiska.NIEDOSTEPNE)
        with self.assertRaises(ValueError):
            self.rezerwacje.utworz_rezerwacje(klient, 3, JUTRO, 14, 16)
        self.pracownik.przelacz_status(3)
        r = self.rezerwacje.utworz_rezerwacje(klient, 3, JUTRO, 14, 16)
        self.assertEqual(r.stanowisko_numer, 3)

    def test_zmiana_stawki_nie_zmienia_kosztu_starych_rezerwacji(self):
        klient = self.konta.zarejestruj("Jan", "Kowalski", "111111111", "haslo123")
        stara = self.rezerwacje.utworz_rezerwacje(klient, 1, JUTRO, 14, 16)
        self.pracownik.ustaw_stawke(2000)
        nowa = self.rezerwacje.utworz_rezerwacje(klient, 2, JUTRO, 14, 16)
        stara_z_bazy = repositories.znajdz_rezerwacje(self.conn, stara.id)
        self.assertEqual(stara_z_bazy.koszt_grosze, 2000)
        self.assertEqual(nowa.koszt_grosze, 4000)

    def test_niepoprawna_stawka_jest_odrzucona(self):
        with self.assertRaises(ValueError):
            self.pracownik.ustaw_stawke(0)

    def test_pracownik_moze_anulowac_cudza_rezerwacje(self):
        klient = self.konta.zarejestruj("Jan", "Kowalski", "111111111", "haslo123")
        r = self.rezerwacje.utworz_rezerwacje(klient, 1, JUTRO, 14, 16)
        self.rezerwacje.anuluj_jako_pracownik(r.id)
        self.assertEqual(repositories.znajdz_rezerwacje(self.conn, r.id).status,
                         StatusRezerwacji.ANULOWANA)

    def test_rezerwacja_w_imieniu_klienta_utworzonego_przez_pracownika(self):
        klient, _ = self.klienci.dodaj_klienta("Jan", "Kowalski", "111111111")
        r = self.rezerwacje.utworz_rezerwacje(klient, 1, JUTRO, 10, 12)
        id_wszystkich = [x.id for x in self.pracownik.wszystkie_rezerwacje()]
        self.assertIn(r.id, id_wszystkich)


if __name__ == "__main__":
    unittest.main()