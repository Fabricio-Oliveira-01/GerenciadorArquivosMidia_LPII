from abc import ABC, abstractmethod
from datetime import datetime, timedelta

from excecoes import DadoInvalidoException
from plano import Plano
from gerenciador.modelos.enums.statusarquivo import StatusArquivo
from tag import Tag

class Arquivo(ABC):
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
                 tag: Tag | None = None): # opcional

        self._id = id
        self._nome = nome
        self._caminho_fisico = caminho_fisico
        self._tamanho_bytes = tamanho_bytes
        self._extensao = extensao
        self._status = status
        self._status_previo = status_previo
        self._data_criacao = data_criacao
        self._data_exclusao = data_exclusao
        self._compactado = compactado
        self._tag = tag

    # Propriedades
    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def caminho_fisico(self) -> str:
        return self._caminho_fisico

    @property
    def tamanho_bytes(self) -> int:
        return self._tamanho_bytes

    @property
    def extensao(self) -> str:
        return self._extensao

    @property
    def status(self) -> StatusArquivo:
        return self._status

    @property
    def status_previo(self) -> StatusArquivo:
        return self._status_previo

    @property
    def data_criacao(self) -> datetime:
        return self._data_criacao

    @property
    def data_exclusao(self) -> datetime | None:
        return self._data_exclusao

    @property
    def compactado(self) -> bool:
        return self._compactado

    @property
    def tag(self) -> Tag | None:
        return self._tag

    # Métodos
    @abstractmethod
    def validar_upload(self, plano: Plano) -> None:
        pass

    def concluir_processamento(self) -> None:
        if self._status != StatusArquivo.EM_PROCESSAMENTO:
            raise DadoInvalidoException(
                "O arquivo não está em processamento."
            )

        self._status = StatusArquivo.ATIVO

    def arquivar(self) -> None:
        if self._status != StatusArquivo.ATIVO:
            raise DadoInvalidoException("Somente arquivos ativos podem ser arquivados.")

        self._status = StatusArquivo.ARQUIVADO

    def desarquivar(self) -> None:
        if self._status != StatusArquivo.ARQUIVADO:
            raise DadoInvalidoException("O arquivo não está arquivado.")

        self._status = StatusArquivo.ATIVO

    def mover_para_lixeira(self) -> None:
        if self._status not in (
            StatusArquivo.ATIVO,
            StatusArquivo.ARQUIVADO
        ):
            raise DadoInvalidoException(
                "Somente arquivos ativos ou arquivados podem ir para a lixeira."
            )

        self._status_previo = self._status
        self._status = StatusArquivo.NA_LIXEIRA
        self._data_exclusao = datetime.now()

    def restaurar(self) -> None:
        if self._status != StatusArquivo.NA_LIXEIRA:
            raise DadoInvalidoException("O arquivo não está na lixeira.")

        if datetime.now() > self._data_exclusao + timedelta(days=20):
            raise DadoInvalidoException(
                "O prazo para restaurar o arquivo expirou."
            )

        self._status = self._status_previo
        self._data_exclusao = None

    def excluir_definitivamente(self) -> None:
        if self._status != StatusArquivo.NA_LIXEIRA:
            raise DadoInvalidoException(
                "Somente arquivos na lixeira podem ser excluídos definitivamente."
            )

        self._status = StatusArquivo.EXCLUIDO

    def adicionar_tag(self, tag: Tag) -> None:
        if tag is None:
            raise DadoInvalidoException("Informe uma tag válida.")

        if self._status == StatusArquivo.ARQUIVADO:
            raise DadoInvalidoException(
                "Não é possível adicionar uma tag a um arquivo arquivado."
            )

        if self._tag is not None:
            raise DadoInvalidoException("O arquivo já possui uma tag.")

        self._tag = tag