from abc import ABC, abstractmethod
from datetime import datetime

from plano import Plano
# importar StatusArquivo
# importar VersaoArquivo
# importar Tag

class Arquivo(ABC):
    def __init__(self,
                 id: str,
                 nome: str, 
                 caminho_fisico: str, 
                 tamanho_bytes: int, 
                 extensao: str,
                 status: StatusArquivo, 
                 status_previo: StatusArquivo, 
                 data_criacao: datetime,
                 data_exclusao: datetime | None,
                 compactado: bool):

        self._id = id
        self._nome = nome
        self._caminho_fisico = caminho_fisico
        self._tamanho_bytes = tamanho_bytes
        self._extensao = extensao
        self._status = status
        self._status_previo = status_previo
        self._data_criacao = data_criacao
        self._data_exclusao = data_exclusao
        self._compactado = compactado

    @abstractmethod
    def validar_upload(self, plano: Plano) -> None:
        pass

    def concluir_processamento(self) -> None:
        pass

    def arquivar(self) -> None:
        pass

    def desarquivar(self) -> None:
        pass

    def trancar(self) -> None:
        pass

    def destrancar(self) -> None:
        pass

    def mover_para_lixeira(self) -> None:
        pass

    def restaurar(self) -> None:
        pass

    def excluir_definitivamente(self) -> None:
        pass

    def adicionar_versao(self, novo_tamanho: int) -> VersaoArquivo:
        pass

    def adicionar_tag(self, tag: Tag) -> None:
        pass