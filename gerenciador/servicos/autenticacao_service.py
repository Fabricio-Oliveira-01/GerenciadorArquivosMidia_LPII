from gerenciador.excecoes import CredenciaisInvalidasException
from gerenciador.modelos.enums import Perfil


class AutenticacaoService:
    def __init__(self, repo_usuarios):
        self._usuarios = repo_usuarios

    def buscar_por_email(self, email: str):
        email = (email or "").strip().lower()
        return next((u for u in self._usuarios.todos() if u.email == email), None)

    # O login do usuario so aceita usuario comum; o do administrador, so o admin
    def entrar(self, email: str, senha: str, perfil: Perfil):
        usuario = self.buscar_por_email(email)
        if usuario is None or usuario.get_perfil() is not perfil:
            raise CredenciaisInvalidasException("E-mail ou senha inválidos.")
        try:
            ok = usuario.autenticar(senha)      # RN15 fica no modelo
        finally:
            self._usuarios.salvar()             # guarda tentativas/bloqueio mesmo com erro
        if not ok:
            raise CredenciaisInvalidasException("E-mail ou senha inválidos.")
        return usuario
