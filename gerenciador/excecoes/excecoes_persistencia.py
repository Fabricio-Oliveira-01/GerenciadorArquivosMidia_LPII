
from .excecoes_base import PersistenciaException

class DadosPersistidosInvalidosException(PersistenciaException):
    """Dados armazenados apresentam formato ou conteúdo inválido."""

class FalhaPersistenciaException(PersistenciaException):
    """Falha ao salvar, consultar ou atualizar dados persistidos."""
