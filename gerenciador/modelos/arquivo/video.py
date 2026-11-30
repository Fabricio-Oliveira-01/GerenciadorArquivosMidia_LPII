from datetime import datetime

from excecoes import DadoInvalidoException
from arquivo import Arquivo
from plano import Plano
from usuario import Usuario
from gerenciador.modelos.enums.statusarquivo import StatusArquivo
from reproduzivel import Reproduzivel

class Video(Arquivo, Reproduzivel):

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
                 resolucao_altura: int,
                 taxa_quadros: int):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, compactado
        )

        self._duracao_seg = duracao_seg
        self._resolucao_altura = resolucao_altura
        self._taxa_quadros = taxa_quadros

    @property
    def duracao_seg(self) -> int:
        return self._duracao_seg

    @property
    def resolucao_altura(self) -> int:
        return self._resolucao_altura

    @property
    def taxa_quadros(self) -> int:
        return self._taxa_quadros

    def validar_upload(self, plano: Plano) -> None:
        if self._duracao_seg > plano.duracao_max_video:
            raise DadoInvalidoException(
                "A duração do vídeo ultrapassa o limite permitido pelo plano."
            )

    def reproduzir(self, usuario: Usuario) -> None:
        pass