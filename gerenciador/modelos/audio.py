from gerenciador.modelos.arquivo import Arquivo
from datetime import datetime
# importar Plano
# importar StatusArquivo
# importar Usuario

class Audio(Arquivo):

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

    def validar_upload(self, plano: Plano) -> None:
        pass

    def reproduzir(self, usuario: Usuario) -> None:
        pass