import hashlib
import hmac
import secrets
from gerenciador.excecoes import DadoInvalidoException
ITERACOES_PADRAO = 600_000

def gerar_hash_senha(
    senha: str,
    iteracoes: int = ITERACOES_PADRAO
) -> str:

    if not isinstance(senha, str) or len(senha) < 8:
        raise DadoInvalidoException(
            "A senha deve possuir pelo menos 8 caracteres."
        )

    if not isinstance(iteracoes, int) or iteracoes < 1:
        raise DadoInvalidoException("Número de iterações inválido.")

    sal = secrets.token_bytes(16)

    hash_senha = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        sal,
        iteracoes
    )

    return (
        f"pbkdf2_sha256${iteracoes}$"
        f"{sal.hex()}${hash_senha.hex()}"
    )

def verificar_senha(senha: str, senha_hash: str) -> bool:
    if not isinstance(senha, str) or not isinstance(senha_hash, str):
        return False

    try:
        algoritmo, iteracoes_texto, sal_hex, hash_original = (
            senha_hash.split("$")
        )

        if algoritmo != "pbkdf2_sha256":
            return False

        iteracoes = int(iteracoes_texto)
        sal = bytes.fromhex(sal_hex)
        hash_original_bytes = bytes.fromhex(hash_original)

        if iteracoes < 1 or len(sal) != 16:
            return False

        hash_calculado = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            sal,
            iteracoes
        )

        return hmac.compare_digest(
            hash_calculado,
            hash_original_bytes
        )

    except (ValueError, TypeError):
        return False