
from datetime import datetime

from .excecoes_base import SegurancaException


class AcessoNegadoException(SegurancaException):
    """Usuário não possui permissão para realizar a operação."""


class CredenciaisInvalidasException(SegurancaException):
    """Senha ou credenciais informadas são inválidas."""

class UsuarioBloqueadoException(SegurancaException):
    def __init__(self, bloqueado_ate: datetime | None = None):
        self.bloqueado_ate = bloqueado_ate

        mensagem = "Usuário temporariamente bloqueado."

        if bloqueado_ate is not None:
            mensagem += f" Bloqueado até: {bloqueado_ate}."

        super().__init__(mensagem)

class UsuarioSuspensoException(SegurancaException):
    """Usuário está suspenso e não pode acessar o sistema."""
