
from .excecoes_base import CompartilhamentoException

class CompartilhamentoInvalidoException(CompartilhamentoException):
    """Compartilhamento não atende às regras."""

class LimiteCompartilhamentoException(CompartilhamentoException):
    """Limite de compartilhamentos do plano foi atingido."""

class CompartilhamentoExpiradoException(CompartilhamentoException):
    """O compartilhamento expirou."""

class TransicaoInvalidaException(CompartilhamentoException):
    """Mudança de estado do compartilhamento não permitida."""
