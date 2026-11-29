from gerenciador.modelos.arquivo import Arquivo
from datetime import datetime
# importar Plano
# importar StatusArquivo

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

    def validar_upload(self, plano: Plano) -> None:
        pass

    def compactar(self) -> int:
        pass