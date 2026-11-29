
from .excecoes_base import UsuarioException

class UsuarioNaoEncontradoException(UsuarioException):
    """Usuário não encontrado."""

class EmailJaCadastradoException(UsuarioException):
    """E-mail informado já está cadastrado."""

class OperacaoAdministrativaInvalidaException(UsuarioException):
    """Operação administrativa não permitida."""

class UsuarioSomenteLeituraException(UsuarioException):
    """Usuário está em modo somente leitura."""


class CotaExcedidaException(UsuarioException):
    """Cota de armazenamento do usuário foi excedida."""
