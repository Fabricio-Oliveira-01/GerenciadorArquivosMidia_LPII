from datetime import datetime

from excecoes import DadoInvalidoException
from arquivo import Arquivo
from plano import Plano
from usuario import Usuario
from gerenciador.modelos.enums.statusarquivo import StatusArquivo
from reproduzivel import Reproduzivel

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
                 compactado: bool,
                 duracao_seg: int,
                 bitrate_kbps: int,
                 artista: str,
                 reproducoes: int):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, compactado
        )

        self._duracao_seg = duracao_seg
        self._bitrate_kbps = bitrate_kbps
        self._artista = artista
        self._reproducoes = reproducoes

    @property
    def duracao_seg(self) -> int:
        return self._duracao_seg

    @property
    def bitrate_kbps(self) -> int:
        return self._bitrate_kbps

    @property
    def artista(self) -> str:
        return self._artista

    @property
    def reproducoes(self) -> int:
        return self._reproducoes

    def validar_upload(self, plano: Plano) -> None:
        if self._bitrate_kbps < 64:
            raise DadoInvalidoException(
                "O áudio deve possuir bitrate mínimo de 64 kbps."
            )

    def reproduzir(self, usuario: Usuario) -> None:
        self._reproducoes += 1