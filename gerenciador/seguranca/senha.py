# Risco 05: guarda so salt + hash; compara com hmac.compare_digest.
import hashlib
import hmac
import secrets


def _hash(senha: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(salt), 100_000).hex()


def gerar_credenciais(senha: str) -> tuple[str, str]:
    salt = secrets.token_hex(16)
    return salt, _hash(senha, salt)


def verificar_senha(senha: str, salt: str, senha_hash: str) -> bool:
    return hmac.compare_digest(_hash(senha or "", salt), senha_hash)
