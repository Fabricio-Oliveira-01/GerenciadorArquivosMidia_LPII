from datetime import datetime

from gerenciador.excecoes import ArquivoInvalidoException
from gerenciador.modelos.arquivo.arquivo import Arquivo
from gerenciador.modelos.plano import Plano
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
                 largura: int,
                 altura: int,
                 **kwargs):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, **kwargs
        )

        self._largura = largura
        self._altura = altura

    def _dados_especificos(self) -> dict:
        return {"largura": self._largura, "altura": self._altura}

    def validar_upload(self, plano: Plano) -> None:
        super().validar_upload(plano)   # RN03
        if self._largura > 8000 or self._altura > 8000:
            raise ArquivoInvalidoException(
                "A imagem não pode ultrapassar 8000x8000 pixels."
            )