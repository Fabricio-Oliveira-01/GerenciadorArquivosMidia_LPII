
from .excecoes_base import PersistenciaException

class DadosPersistidosInvalidosException(PersistenciaException):
    pass

class FalhaPersistenciaException(PersistenciaException):
    pass
