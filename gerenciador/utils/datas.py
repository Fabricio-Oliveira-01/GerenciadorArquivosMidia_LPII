from datetime import datetime

from gerenciador.excecoes import DadoInvalidoException


def datetime_para_texto(data: datetime | None) -> str | None:
    """Converte um objeto datetime para texto no formato ISO."""

    if data is None:
        return None

    if not isinstance(data, datetime):
        raise DadoInvalidoException(
            "O valor informado precisa ser uma data."
        )

    return data.isoformat()


def texto_para_datetime(texto: str | None) -> datetime | None:
    """Converte um texto no formato ISO para datetime."""

    if texto is None:
        return None

    if not isinstance(texto, str):
        raise DadoInvalidoException(
            "O valor informado precisa ser um texto."
        )

    try:
        return datetime.fromisoformat(texto)

    except ValueError:
        raise DadoInvalidoException(
            "Formato de data inválido."
        )