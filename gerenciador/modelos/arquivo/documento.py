from datetime import datetime

from excecoes import DadoInvalidoException
from arquivo import Arquivo
from plano import Plano
from gerenciador.modelos.enums.statusarquivo import StatusArquivo

class Documento(Arquivo):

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
                 numero_paginas: int,
                 formato: str):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, compactado
        )

        self._numero_paginas = numero_paginas
        self._formato = formato

    def validar_upload(self, plano: Plano) -> None:
        if self._numero_paginas > 300:
            raise DadoInvalidoException(
                "O documento não pode ultrapassar 300 páginas."
            )

    def compactar(self) -> int:
        pass