from datetime import datetime

class VersaoArquivo:

    def __init__(self,
                 numero_versao: int,
                 caminho_backup: str,
                 tamanho_bytes: int,
                 data_criacao: datetime,
                 autor_id: str):

        self._numero_versao = numero_versao
        self._caminho_backup = caminho_backup
        self._tamanho_bytes = tamanho_bytes
        self._data_criacao = data_criacao
        self._autor_id = autor_id

    def eh_atual(self) -> bool:
        pass