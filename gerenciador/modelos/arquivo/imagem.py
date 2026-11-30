from datetime import datetime

from excecoes import DadoInvalidoException
from arquivo import Arquivo
from plano import Plano
from gerenciador.modelos.enums.statusarquivo import StatusArquivo

class Imagem(Arquivo):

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
                 compactado: bool,
                 largura: int,
                 altura: int):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, compactado
        )

        self._largura = largura
        self._altura = altura

    @property
    def largura(self) -> int:
        return self._largura

    @property
    def altura(self) -> int:
        return self._altura

    def validar_upload(self, plano: Plano) -> None:
        if self._largura > 8000 or self._altura > 8000:
            raise DadoInvalidoException(
                "A imagem não pode ultrapassar 8000x8000 pixels."
            )