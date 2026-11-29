
class SistemaException(Exception):
    """Exceção base para erros previstos."""


class DadoinvalidoException(SistemaException):
    """Erro relacionado à validação de dados."""


class ArquivoException(SistemaException):
    """Erro relacionado a arquivos."""


class PastaException(SistemaException):
    """Erro relacionado a pastas."""


class UsuarioException(SistemaException):
    """Erro relacionado a usuários."""


class SegurancaException(SistemaException):
    """Erro relacionado à autenticação e autorização."""


class PersistenciaException(SistemaException):
    """Erro relacionado ao armazenamento de dados."""
