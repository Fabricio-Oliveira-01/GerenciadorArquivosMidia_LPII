import re

from gerenciador.excecoes import DadoInvalidoException


def validar_texto_obrigatorio(valor, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise DadoInvalidoException(f"O campo '{campo}' é obrigatório.")
    return valor.strip()


def validar_email(email: str) -> str:
    email = validar_texto_obrigatorio(email, "e-mail").lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise DadoInvalidoException("E-mail inválido.")
    return email
