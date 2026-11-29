
from .excecoes_base import UsuarioException

class UsuarioNaoEncontradoException(UsuarioException):
    def __init__(self, usuario_id=None):
        self.usuario_id = usuario_id

        mensagem = "Usuário não encontrado."

        if usuario_id is not None:
            mensagem = f"Usuário com ID '{usuario_id}' não encontrado."

        super().__init__(mensagem)

class EmailJaCadastradoException(UsuarioException):
    def __init__(self, email):
        self.email = email

        super().__init__(
            f"O e-mail '{email}' já está cadastrado."
        )
