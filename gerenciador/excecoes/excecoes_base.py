
class SistemaException(Exception):
    """Classe base de todas as exceções do sistema."""


class DadoInvalidoException(SistemaException):
    """Erro relacionado à validação de dados."""


class ArquivoException(SistemaException):
    """Erros relacionados aos arquivos."""


class PastaException(SistemaException):
    """Erros relacionados às pastas."""


class UsuarioException(SistemaException):
    """Erros relacionados aos usuários."""


class SegurancaException(SistemaException):
    """Erros relacionados à segurança e permissões."""


class PersistenciaException(SistemaException):
    """Erros relacionados à persistência dos dados."""


class CompartilhamentoException(SistemaException):
    """Erros relacionados aos compartilhamentos."""
