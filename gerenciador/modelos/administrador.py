from __future__ import annotations

from gerenciador.excecoes import DadoInvalidoException, OperacaoAdministrativaInvalidaException
from gerenciador.modelos.enums import Perfil, StatusArquivo
from gerenciador.modelos.constantes import RESOLUCAO_SEM_LIMITE
from gerenciador.modelos.plano import Plano
from gerenciador.modelos.usuario import Usuario
from gerenciador.modelos.usuario_comum import UsuarioComum

class Administrador(Usuario):
    def __init__(self, nome: str, email: str, salt: str, senha: str, 
                 nivel_acesso: int = 1, *, id_: str | None = None):
        super().__init__(nome, email, salt, senha, id_ = id_)
        if nivel_acesso < 1:
            raise DadoInvalidoException("O nível de acesso deve ser de um administrador")
        self._nivel_acesso = nivel_acesso

    @property
    def nivel_acesso(self) -> int:
        return self._nivel_acesso

    #Nao pode suspender administrador. Assim sempre fica um ativo
    def suspender_usuario(self, usuario: UsuarioComum) -> None:
        self._exigir_usuario_comum(usuario)
        if not usuario.suspenso:
            raise OperacaoAdministrativaInvalidaException("Usuario não está suspenso.")
        usuario.suspenso = False
        usuario.tentativas_falhas = 0
        usuario.bloqueado_ate = None

    def alterar_plano_usuario(self, usuario: UsuarioComum, plano: Plano) -> None:
        self._exigir_usuario_comum(usuario)
        usuario.alterar_plano(plano)

    def consultar_auditoria(self, servico_auditoria, usuario_id: str | None = None) -> list:
        return servico_auditoria.consultar(self, usuario_id)

    @staticmethod
    def _exigir_usuario_comum(usuario) -> None:
        if not isinstance(usuario, UsuarioComum):
            raise OperacaoAdministrativaInvalidaException("Válido apenas para usuários comuns")

    def get_perfil(self) -> Perfil:
        return Perfil.ADMINISTRADOR

    def pode_acessar(self, arquivo) -> bool:
        return True

    def pode_excluir_definitivamente(self, arquivo) -> bool:
        return arquivo.status is StatusArquivo.NA_LIXEIRA

    def resolucao_max_video(self) -> int:
        return RESOLUCAO_SEM_LIMITE

    def _dados_especificos(self) -> dict:
        return {"nicel_acesso": self._nivel_acesso}

    def _carregar_especifico(self, dados: dict) -> None:
        self._nivel_acesso = dados["nivel_acesso"]


#end