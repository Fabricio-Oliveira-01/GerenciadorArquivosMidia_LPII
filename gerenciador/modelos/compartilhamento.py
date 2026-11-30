from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from gerenciador.excecoes import (
    ArquivoSomenteLeituraException,
    CompartilhamentoExpiradoException,
    CompartilhamentoInvalidoException,
    DadoInvalidoException,
    LimiteCompartilhamentoException,
    TransicaoInvalidaException,
)

from gerenciador.modelos.constantes import VALIDADE_PADRAO_COMPARTILHAMENTO_DIAS
from gerenciador.modelos.enums import Permissao, StatusArquivo, StatusCompartilhamento
from gerenciador.modelos.plano import Plano
from gerenciador.utils.datas import datetime_para_texto, texto_para_datetime

C = StatusCompartilhamento

# Estados de compartilhamento
TRANSICOES_COMPARTILHAMENTO: dict[StatusCompartilhamento, set[StatusCompartilhamento]] = {
    C.PENDENTE: {C.ATIVO, C.RECUSADO, C.REVOGADO, C.EXPIRADO},
    C.ATIVO: {C.REVOGADO, C.EXPIRADO},
    C.RECUSADO: set(),
    C.REVOGADO: set(),
    C.EXPIRADO: set(),
}

class Compartilhamento:
    def __init__(self, arquivo_id: str, proprietario_id: str, destinatario_id: str,
                 permissao: Permissao, data_expiracao: datetime, *,
                 id_: str | None = None, status: StatusCompartilhamento = C.PENDENTE):
        self._id = id_ or str(uuid.uuid4())
        self._arquivo_id = arquivo_id
        self._proprietario_id = proprietario_id
        self._destinatario_id = destinatario_id
        self._permissao = permissao
        self._data_expiracao = data_expiracao
        self._status = status

    @classmethod
    def criar(
        cls, arquivo, proprietario_id: str, destinatario_id: str, permissao: Permissao,
        plano: Plano, ativos_do_proprietario: int, dias_validade: int | None = None,
        agora: datetime | None = None,
    ) -> "Compartilhamento":
        """`ativos_do_proprietario` = pendentes + ativos"""
        if arquivo.dono_id != proprietario_id:
            raise CompartilhamentoInvalidoException("Só o dono do arquivo pode compartilhá-lo.")
        if destinatario_id == proprietario_id:
            raise CompartilhamentoInvalidoException("Não é possível compartilhar consigo mesmo.")
        if arquivo.status is StatusArquivo.ARQUIVADO:
            raise ArquivoSomenteLeituraException()
        if arquivo.status is not StatusArquivo.ATIVO:
            raise CompartilhamentoInvalidoException("Só arquivos ativos podem ser compartilhados")
        if ativos_do_proprietario >= plano.limite_compartilhamentos:
            raise LimiteCompartilhamentoException()
        dias = VALIDADE_PADRAO_COMPARTILHAMENTO_DIAS if dias_validade is None else dias_validade
        if dias <= 0:
            raise DadoInvalidoException("A validade deve ser de pelo menos 1 dia.")
        expiracao = (agora or datetime.now()) + timedelta(days = dias)

        return cls(arquivo.id, proprietario_id, destinatario_id, permissao, expiracao)

    @property
    def id(self) -> str:
        return self._id
    
    @property
    def arquivo_id(self) -> str:
        return self._arquivo_id

    @property
    def proprietario_id(self) -> str:
        return self._proprietario_id

    @property
    def destinatario_id(self) -> str:
        return self._destinatario_id
    
    @property
    def permissao(self) -> Permissao:
        return self._permissao

    @property
    def status(self) -> StatusCompartilhamento:
        return self._status

    @property
    def data_expiracao(self) -> datetime:
        return self._data_expiracao

    def aceitar(self, agora: datetime | None = None) -> None:
        if self._verificar_expiracao(agora):
            raise CompartilhamentoExpiradoException()
        self._transitar(C.ATIVO)

    def recusar(self) -> None:
        self._transitar(C.RECUSADO)

    def revogar(self) -> None:
        self._transitar(C.REVOGADO)

    # Confere a data de acesso e marca expirado, se necessario
    def esta_vigente(self, agora: datetime | None = None) -> bool:
        self._verificar_expiracao(agora)
        return self._status is C.ATIVO

    # Edicao inclui leitura
    def permite(self, permissao: Permissao) -> bool:
        return permissao is Permissao.LEITURA or self._permissao is Permissao.EDICAO

    # Compartilhar de novo com o mesmo usuario atualiza o arquivo, nao duplica
    def atualizar_permissao(self, nova: Permissao) -> None:
        if self._status not in (C.PENDENTE, C.ATIVO):
            raise CompartilhamentoInvalidoException("Compartilhamento encerrado não pode ser alterado")
        self._permissao = nova

    def _verificar_expiracao(self, agora: datetime | None) -> bool:
        if self._status in (C.PENDENTE, C.ATIVO) and (agora or datetime.now()) >= self._data_expiracao:
            self._status = C.EXPIRADO
            return True
        return False

    def _transitar(self, novo: StatusCompartilhamento) -> None:
        if novo not in TRANSICOES_COMPARTILHAMENTO[self._status]:
            raise TransicaoInvalidaException(
                f"Transição não permitida: {self._status.name} -> {novo.name}.")
        self._status = novo

    def to_dict(self) -> dict:
        return {"id": self._id, "arquivo_id": self._arquivo_id,
                "proprietario_id": self._proprietario_id,
                "destinatario_id": self._destinatario_id,
                "permissao": self._permissao.name, "status": self._status.name,
                "data_expiracao": datetime_para_texto(self._data_expiracao)}

    @classmethod
    def from_dict(cls, dados: dict) -> "Compartilhamento":
        return cls(dados["arquivo_id"], dados["proprietario_id"],
                   dados["destinatario_id"], Permissao[dados["permissao"]],
                   texto_para_datetime(dados["data_expiracao"]),
                   id_ = dados["id"], status = StatusCompartilhamento[dados["status"]])


#end
    