"""Hashowanie haseł i PIN-u (hashlib, skrót z indywidualną solą)."""
import hashlib
import secrets
import string

ITERACJE = 200_000


def wygeneruj_sol() -> str:
    return secrets.token_hex(16)


def hashuj(haslo: str, sol: str) -> str:
    skrot = hashlib.pbkdf2_hmac(
        "sha256", haslo.encode("utf-8"), bytes.fromhex(sol), ITERACJE
    )
    return skrot.hex()


def sprawdz(haslo: str, sol: str, zapisany_hash: str) -> bool:
    return secrets.compare_digest(hashuj(haslo, sol), zapisany_hash)


def wygeneruj_haslo_tymczasowe(dlugosc: int = 8) -> str:
    znaki = string.ascii_letters + string.digits
    return "".join(secrets.choice(znaki) for _ in range(dlugosc))