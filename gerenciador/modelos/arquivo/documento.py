from datetime import datetime

from gerenciador.excecoes import ArquivoInvalidoException
from gerenciador.modelos.arquivo.arquivo import Arquivo
from gerenciador.modelos.plano import Plano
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
                 numero_paginas: int,
                 formato: str,
                 **kwargs):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, **kwargs
        )

        self._numero_paginas = numero_paginas
        self._formato = formato

    def _dados_especificos(self) -> dict:
        return {"numero_paginas": self._numero_paginas, "formato": self._formato}

    def validar_upload(self, plano: Plano) -> None:
        super().validar_upload(plano)   # RN03
        if self._numero_paginas > 300:
            raise ArquivoInvalidoException(
                "O documento não pode ultrapassar 300 páginas."
            )