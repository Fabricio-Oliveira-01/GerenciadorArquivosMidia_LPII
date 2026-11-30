from datetime import datetime

from gerenciador.utils.datas import datetime_para_texto, texto_para_datetime


# Backup de uma versao anterior do arquivo (RN09). Ocupa cota (RN07).
# autor_id = quem enviou a nova versao (o dono ou alguem com permissao de Edicao).
class VersaoArquivo:
    def __init__(self, numero_versao: int, caminho_backup: str, tamanho_bytes: int, autor_id: str,
                 data_criacao: datetime | None = None):
        self._numero_versao = numero_versao
        self._caminho_backup = caminho_backup
        self._tamanho_bytes = tamanho_bytes
        self._autor_id = autor_id
        self._data_criacao = data_criacao or datetime.now()

    @property
    def numero_versao(self) -> int:
        return self._numero_versao

    @property
    def caminho_backup(self) -> str:
        return self._caminho_backup

    @property
    def tamanho_bytes(self) -> int:
        return self._tamanho_bytes

    @property
    def autor_id(self) -> str:
        return self._autor_id

    @property
    def data_criacao(self) -> datetime:
        return self._data_criacao

    def to_dict(self) -> dict:
        return {"numero_versao": self._numero_versao, "caminho_backup": self._caminho_backup,
                "tamanho_bytes": self._tamanho_bytes, "autor_id": self._autor_id,
                "data_criacao": datetime_para_texto(self._data_criacao)}

    @classmethod
    def from_dict(cls, d: dict) -> "VersaoArquivo":
        return cls(d["numero_versao"], d["caminho_backup"], d["tamanho_bytes"], d["autor_id"],
                   texto_para_datetime(d["data_criacao"]))
