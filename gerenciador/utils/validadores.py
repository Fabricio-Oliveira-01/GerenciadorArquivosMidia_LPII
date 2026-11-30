import re
from pathlib import Path
from gerenciador.excecoes import DadoInvalidoException

EXTENSOES_POR_TIPO = {
    "documento": {".pdf", ".doc", ".docx", ".txt", ".odt"},
    "imagem": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"},
    "audio": {".mp3", ".wav", ".ogg", ".m4a", ".flac"},
    "video": {".mp4", ".avi", ".mkv", ".mov", ".webm"},
}

def normalizar_nome(nome: str) -> str:
    if not isinstance(nome, str):
        raise DadoInvalidoException("O nome deve ser um texto.")

    return nome.strip().casefold()


def validar_texto_obrigatorio(texto: str, campo: str = "Campo") -> str:
    if not isinstance(texto, str) or not texto.strip():
        raise DadoInvalidoException(f"{campo} não pode ficar vazio.")

    return texto.strip()


def validar_nome_arquivo(nome: str) -> str:
    nome = validar_texto_obrigatorio(nome, "Nome do arquivo")

    if nome in {".", ".."}:
        raise DadoInvalidoException("Nome de arquivo inválido.")

    if any(caractere in nome for caractere in '<>:"/\\|?*'):
        raise DadoInvalidoException(
            "O nome do arquivo contém caracteres inválidos."
        )

    if nome.endswith("."):
        raise DadoInvalidoException(
            "O nome do arquivo não pode terminar com ponto."
        )

    return nome

def validar_email(email: str) -> str:
    email = validar_texto_obrigatorio(email, "E-mail").lower()

    padrao = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    if not re.fullmatch(padrao, email):
        raise DadoInvalidoException("E-mail inválido.")

    return email


def identificar_tipo(nome_arquivo: str) -> str:
    extensao = Path(nome_arquivo).suffix.lower()

    for tipo, extensoes in EXTENSOES_POR_TIPO.items():
        if extensao in extensoes:
            return tipo

    raise DadoInvalidoException(
        f"Extensão de arquivo não suportada: {extensao or 'sem extensão'}."
    )
def validar_tamanho(tamanho: int, limite: int) -> bool:
    if not isinstance(tamanho, int) or isinstance(tamanho, bool):
        raise DadoInvalidoException("O tamanho deve ser um número inteiro.")

    if not isinstance(limite, int) or isinstance(limite, bool):
        raise DadoInvalidoException("O limite deve ser um número inteiro.")

    if tamanho < 0 or limite < 0:
        raise DadoInvalidoException(
            "O tamanho e o limite não podem ser negativos."
        )

    if tamanho > limite:
        raise DadoInvalidoException(
            "O arquivo ultrapassa o tamanho permitido."
        )

    return True