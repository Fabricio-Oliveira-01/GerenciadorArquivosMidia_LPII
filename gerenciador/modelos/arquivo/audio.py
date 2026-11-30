from datetime import datetime

from gerenciador.excecoes import ArquivoInvalidoException
from gerenciador.modelos.arquivo.arquivo import Arquivo
from gerenciador.modelos.plano import Plano
from gerenciador.modelos.reproduzivel import Reproduzivel
from gerenciador.modelos.enums.statusarquivo import StatusArquivo

class Audio(Arquivo, Reproduzivel):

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
                 duracao_seg: int,
                 bitrate_kbps: int,
                 artista: str,
                 reproducoes: int,
                 **kwargs):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, **kwargs
        )

        self._duracao_seg = duracao_seg
        self._bitrate_kbps = bitrate_kbps
        self._artista = artista
        self._reproducoes = reproducoes

    @property
    def reproducoes(self) -> int:
        return self._reproducoes

    def _dados_especificos(self) -> dict:
        return {"duracao_seg": self._duracao_seg, "bitrate_kbps": self._bitrate_kbps,
                "artista": self._artista, "reproducoes": self._reproducoes}

    def validar_upload(self, plano: Plano) -> None:
        super().validar_upload(plano)   # RN03
        if self._bitrate_kbps < 64:
            raise ArquivoInvalidoException(
                "O áudio deve possuir bitrate mínimo de 64 kbps."
            )

    @property
    def duracao_seg(self) -> int:
        return self._duracao_seg

    def reproduzir(self, usuario) -> None:
        self._exigir_disponivel()      # o acesso do usuario e conferido no servico
        self._reproducoes += 1