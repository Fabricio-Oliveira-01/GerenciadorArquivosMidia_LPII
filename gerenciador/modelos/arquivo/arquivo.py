from abc import ABC, abstractmethod
from datetime import datetime, timedelta

from gerenciador.excecoes import (
    ArquivoInvalidoException,
    ArquivoNaoEstaNaLixeiraException,
    ArquivoSomenteLeituraException,
    DadoInvalidoException,
    PrazoRestauracaoExpiradoException,
    VersaoArquivoNaoEncontradaException,
)
from gerenciador.modelos.constantes import PRAZO_LIXEIRA_DIAS
from gerenciador.modelos.plano import Plano
from gerenciador.modelos.enums.statusarquivo import StatusArquivo
from gerenciador.modelos.arquivo.versao import VersaoArquivo
from gerenciador.seguranca.validadores import validar_texto_obrigatorio
from gerenciador.utils.datas import datetime_para_texto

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
                 dono_id: str | None = None,
                 pasta_id: str | None = None, # None = raiz
                 versoes: list[VersaoArquivo] | None = None):

        self._id = id
        self._nome = nome
        self._caminho_fisico = caminho_fisico
        self._tamanho_bytes = tamanho_bytes
        self._extensao = extensao
        self._status = status
        self._status_previo = status_previo
        self._data_criacao = data_criacao
        self._data_exclusao = data_exclusao
        self._dono_id = dono_id
        self._pasta_id = pasta_id
        self._versoes = list(versoes or [])   # backups (RN09)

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
    def dono_id(self) -> str | None:
        return self._dono_id

    @property
    def pasta_id(self) -> str | None:
        return self._pasta_id

    @property
    def versoes(self) -> list[VersaoArquivo]:
        return list(self._versoes)

    # RN07: arquivo + versoes ocupam a cota
    @property
    def espaco_ocupado(self) -> int:
        return self._tamanho_bytes + sum(v.tamanho_bytes for v in self._versoes)

    # Métodos
    # RN03 vale para todos; cada subclasse chama super() e soma sua regra (RN02)
    @abstractmethod
    def validar_upload(self, plano: Plano) -> None:
        if self._tamanho_bytes > plano.tamanho_max_arquivo:
            raise ArquivoInvalidoException(
                f"O arquivo ultrapassa o tamanho máximo do plano {plano.nome} "
                f"({plano.tamanho_max_arquivo // (1024 * 1024)} MB)."
            )

    # Usado por Reproduzivel: so da para tocar/abrir o que nao esta na lixeira
    def _exigir_disponivel(self) -> None:
        if self._status not in (StatusArquivo.ATIVO, StatusArquivo.ARQUIVADO):
            raise DadoInvalidoException("O arquivo não está disponível.")

    # RN05: arquivo arquivado e somente leitura
    def _exigir_editavel(self) -> None:
        if self._status == StatusArquivo.ARQUIVADO:
            raise ArquivoSomenteLeituraException(self._nome)
        if self._status != StatusArquivo.ATIVO:
            raise DadoInvalidoException("Só é possível alterar arquivos ativos.")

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

    # RN06
    def prazo_lixeira_expirado(self, agora: datetime | None = None) -> bool:
        return (self._status == StatusArquivo.NA_LIXEIRA and
                (agora or datetime.now()) > self._data_exclusao + timedelta(days=PRAZO_LIXEIRA_DIAS))

    def restaurar(self) -> None:
        if self._status != StatusArquivo.NA_LIXEIRA:
            raise ArquivoNaoEstaNaLixeiraException("O arquivo não está na lixeira.")

        if self.prazo_lixeira_expirado():
            raise PrazoRestauracaoExpiradoException(
                "O prazo para restaurar o arquivo expirou."
            )

        self._status = self._status_previo
        self._data_exclusao = None

    def excluir_definitivamente(self) -> None:
        if self._status != StatusArquivo.NA_LIXEIRA:
            raise ArquivoNaoEstaNaLixeiraException(
                "Somente arquivos na lixeira podem ser excluídos definitivamente."
            )

        self._status = StatusArquivo.EXCLUIDO

    # ---- RN05: renomear e mudar de pasta tambem sao bloqueados se ARQUIVADO.
    # A unicidade do nome (RN04) e conferida pelo servico, que conhece a pasta.
    def renomear(self, novo_nome: str) -> None:
        self._exigir_editavel()
        self._nome = validar_texto_obrigatorio(novo_nome, "nome")

    def mover_para_pasta(self, pasta_id: str | None) -> None:
        self._exigir_editavel()
        self._pasta_id = pasta_id

    # Risco 03: ao restaurar com nome ja usado, o servico troca o nome ("Copia_...")
    def ajustar_nome_restauracao(self, novo_nome: str) -> None:
        if self._status != StatusArquivo.NA_LIXEIRA:
            raise ArquivoNaoEstaNaLixeiraException("O arquivo não está na lixeira.")
        self._nome = novo_nome

    # Se a pasta foi apagada enquanto o arquivo estava na lixeira, ele volta para a raiz
    def voltar_para_raiz(self) -> None:
        self._pasta_id = None

    # ---- RN09: o conteudo atual vira backup; acima do limite do plano sai o mais antigo (FIFO).
    # Devolve as versoes descartadas para o servico apagar do disco e liberar a cota.
    def adicionar_versao(self, novo_caminho: str, novo_tamanho: int, plano: Plano,
                         autor_id: str) -> list[VersaoArquivo]:
        self._exigir_editavel()
        numero = self._versoes[-1].numero_versao + 1 if self._versoes else 1
        self._versoes.append(VersaoArquivo(numero, self._caminho_fisico, self._tamanho_bytes, autor_id))
        self._caminho_fisico, self._tamanho_bytes = novo_caminho, novo_tamanho
        descartadas = []
        while len(self._versoes) > plano.limite_versoes:
            descartadas.append(self._versoes.pop(0))
        return descartadas

    def obter_versao(self, numero: int) -> VersaoArquivo:
        for versao in self._versoes:
            if versao.numero_versao == numero:
                return versao
        raise VersaoArquivoNaoEncontradaException("Versão não encontrada.")

    # ---- persistencia
    def _dados_especificos(self) -> dict:
        return {}

    def to_dict(self) -> dict:
        return {
            "tipo": type(self).__name__, "id": self._id, "nome": self._nome,
            "caminho_fisico": self._caminho_fisico, "tamanho_bytes": self._tamanho_bytes,
            "extensao": self._extensao, "status": self._status.name,
            "status_previo": self._status_previo.name if self._status_previo else None,
            "data_criacao": datetime_para_texto(self._data_criacao),
            "data_exclusao": datetime_para_texto(self._data_exclusao),
            "dono_id": self._dono_id, "pasta_id": self._pasta_id,
            "versoes": [v.to_dict() for v in self._versoes],
            **self._dados_especificos(),
        }
