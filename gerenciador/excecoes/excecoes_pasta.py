
from .excecoes_base import PastaException

class PastaCiclicaException(PastaException):
    """Operação criaria um ciclo na hierarquia de pastas."""



class PastaNaoVaziaException(PastaException):
    """Não é possível remover uma pasta que contém itens."""


class ProfundidadeExcedidaException(PastaException):
    """Limite máximo de profundidade das pastas foi excedido."""
