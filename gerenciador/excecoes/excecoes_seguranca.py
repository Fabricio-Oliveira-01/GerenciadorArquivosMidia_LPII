
from .excecoes_base import SegurancaException


class AcessoNegadoException(SegurancaException):
    def __init__(
        self,
        mensagem="Você não tem permissão para realizar esta operação."
    ):
        super().__init__(mensagem)

class CredenciaisInvalidasException(SegurancaException):
    def __init__(self):
        super().__init__("E-mail ou senha inválidos.")


class UsuarioBloqueadoException(SegurancaException):
    def __init__(self, bloqueado_ate=None):
        self.bloqueado_ate = bloqueado_ate

        mensagem = (
            "Usuário temporariamente bloqueado por excesso de tentativas."
        )

        if bloqueado_ate is not None:
            mensagem += f" Tente novamente após {bloqueado_ate}."

        super().__init__(mensagem)


class UsuarioSuspensoException(SegurancaException):
    def __init__(self):
        super().__init__("Esta conta está suspensa.")


class CompartilhamentoInvalidoException(SegurancaException):
    pass

class LimiteCompartilhamentosException(SegurancaException):
    def __init__(self, limite=None):
        self.limite = limite

        mensagem = "O limite de compartilhamentos permitido foi atingido."

        if limite is not None:
            mensagem = f"O limite de {limite} compartilhamentos foi atingido."

        super().__init__(mensagem)

class CompartilhamentoExpiradoException(SegurancaException):
    pass
