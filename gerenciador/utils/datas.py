from datetime import datetime


def datetime_para_texto(valor):
    return valor.isoformat() if valor else None


def texto_para_datetime(texto):
    return datetime.fromisoformat(texto) if texto else None
