from datetime import datetime

from gerenciador.excecoes import ArquivoInvalidoException
from gerenciador.modelos.arquivo.arquivo import Arquivo
from gerenciador.modelos.plano import Plano
from gerenciador.modelos.reproduzivel import Reproduzivel
from gerenciador.modelos.enums.statusarquivo import StatusArquivo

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
                 duracao_seg: int,
                 resolucao_altura: int,
                 taxa_quadros: int,
                 **kwargs):

        super().__init__(
            id, nome, caminho_fisico, tamanho_bytes, extensao,
            status, status_previo, data_criacao, data_exclusao, **kwargs
        )

        self._duracao_seg = duracao_seg
        self._resolucao_altura = resolucao_altura
        self._taxa_quadros = taxa_quadros

    def _dados_especificos(self) -> dict:
        return {"duracao_seg": self._duracao_seg, "resolucao_altura": self._resolucao_altura,
                "taxa_quadros": self._taxa_quadros}

    def validar_upload(self, plano: Plano) -> None:
        super().validar_upload(plano)   # RN03
        if self._duracao_seg > plano.duracao_max_video:
            raise ArquivoInvalidoException(
                "A duração do vídeo ultrapassa o limite permitido pelo plano."
            )

    @property
    def duracao_seg(self) -> int:
        return self._duracao_seg

    def reproduzir(self, usuario) -> None:
        self._exigir_disponivel()      # o acesso do usuario e conferido no servico
        # (video nao guarda contador; so confere se esta disponivel)