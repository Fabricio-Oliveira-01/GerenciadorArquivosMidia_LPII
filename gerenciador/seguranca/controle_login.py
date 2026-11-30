from datetime import datetime, timedelta
from gerenciador.excecoes import (
    CredenciaisInvalidasException,
    UsuarioBloqueadoException
)
from gerenciador.seguranca.senhas import verificar_senha

class ControleTentativasLogin:

    def __init__(
        self,
        max_tentativas: int = 3,
        tempo_bloqueio: int = 5,
        agora=None
    ):
        self.max_tentativas = max_tentativas
        self.tempo_bloqueio = tempo_bloqueio
        self.tentativas = {}
        self.bloqueios = {}
        self.agora = agora or datetime.now

    def verificar_bloqueio(self, usuario_id):

        fim_bloqueio = self.bloqueios.get(usuario_id)

        if fim_bloqueio is None:
            return

        if self.agora() < fim_bloqueio:
            raise UsuarioBloqueadoException(
                "Usuário bloqueado temporariamente. Tente novamente mais tarde."
            )

        self.bloqueios.pop(usuario_id, None)
        self.tentativas.pop(usuario_id, None)

    def registrar_falha(self, usuario_id):

        quantidade = self.tentativas.get(usuario_id, 0) + 1
        self.tentativas[usuario_id] = quantidade

        if quantidade >= self.max_tentativas:
            fim_bloqueio = self.agora() + timedelta(
                minutes=self.tempo_bloqueio
            )

            self.bloqueios[usuario_id] = fim_bloqueio

            raise UsuarioBloqueadoException(
                "Número máximo de tentativas atingido. "
                "Login bloqueado por 5 minutos."
            )

    def registrar_sucesso(self, usuario_id):

        self.tentativas.pop(usuario_id, None)
        self.bloqueios.pop(usuario_id, None)


class Autenticador:

    def __init__(
        self,
        buscar_usuario,
        obter_hash,
        controle=None
    ):
        self.buscar_usuario = buscar_usuario
        self.obter_hash = obter_hash
        self.controle = controle or ControleTentativasLogin()

    def autenticar(self, email: str, senha: str):

        usuario = self.buscar_usuario(email)

        if usuario is None:
            raise CredenciaisInvalidasException(
                "E-mail ou senha incorretos."
            )

        usuario_id = usuario.id

        self.controle.verificar_bloqueio(usuario_id)

        senha_hash = self.obter_hash(usuario)

        if not verificar_senha(senha, senha_hash):
            self.controle.registrar_falha(usuario_id)

            raise CredenciaisInvalidasException(
                "E-mail ou senha incorretos."
            )

        self.controle.registrar_sucesso(usuario_id)

        return usuario