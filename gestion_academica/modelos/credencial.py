"""Verificación de contraseñas mediante PBKDF2 y una sal por credencial."""
import hashlib
import hmac
import secrets


# POO: encapsula la creación y verificación del hash en una responsabilidad propia.
class Credencial:
    ITERACIONES = 210_000

    def __init__(self, texto: str):
        sal = secrets.token_hex(16)
        resumen = hashlib.pbkdf2_hmac("sha256", texto.encode(), bytes.fromhex(sal), self.ITERACIONES).hex()
        self._hash = f"pbkdf2_sha256${self.ITERACIONES}${sal}${resumen}"

    @classmethod
    def desde_hash(cls, valor: str):
        algoritmo, iteraciones, sal, resumen = valor.split("$")
        if algoritmo != "pbkdf2_sha256" or not 1 <= int(iteraciones) <= 2_000_000:
            raise ValueError("Credencial almacenada inválida.")
        if len(bytes.fromhex(sal)) != 16 or len(bytes.fromhex(resumen)) != 32:
            raise ValueError("Credencial almacenada inválida.")
        credencial = cls.__new__(cls)
        credencial._hash = valor
        return credencial

    @property
    def hash(self):
        return self._hash

    def verificar(self, texto: str):
        _, iteraciones, sal, esperado = self._hash.split("$")
        actual = hashlib.pbkdf2_hmac("sha256", texto.encode(), bytes.fromhex(sal), int(iteraciones)).hex()
        return hmac.compare_digest(actual, esperado)
