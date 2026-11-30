from gerenciador.excecoes import AcessoNegadoException, DadoInvalidoException, EmailJaCadastradoException
from gerenciador.modelos.administrador import Administrador
from gerenciador.modelos.plano import Plano
from gerenciador.modelos.usuariocomum import UsuarioComum
from gerenciador.seguranca.senha import gerar_credenciais
from gerenciador.seguranca.validadores import validar_email, validar_texto_obrigatorio


# Contas de usuario: criacao (pelo proprio usuario ou pelo administrador), plano, suspensao e exclusao
class UsuarioService:
    def __init__(self, repo_usuarios, autenticacao, arquivos, compartilhamentos):
        self._usuarios = repo_usuarios
        self._auth = autenticacao
        self._arquivos = arquivos
        self._comp = compartilhamentos

    @staticmethod
    def _exigir_admin(admin) -> None:
        if not isinstance(admin, Administrador):
            raise AcessoNegadoException("Somente o administrador pode fazer isso.")

    def listar(self) -> list[UsuarioComum]:
        return sorted((u for u in self._usuarios.todos() if isinstance(u, UsuarioComum)),
                      key=lambda u: u.nome.casefold())

    # O proprio usuario cria a conta na tela de login (sempre no plano Gratuito)
    def registrar(self, nome, email, senha, confirmacao) -> UsuarioComum:
        if senha != confirmacao:
            raise DadoInvalidoException("As senhas não conferem.")
        return self._criar(nome, email, senha, "Gratuito")

    def cadastrar(self, admin, nome, email, senha, nome_plano="Gratuito") -> UsuarioComum:
        self._exigir_admin(admin)
        return self._criar(nome, email, senha, nome_plano)

    # So cria usuario comum: o sistema tem um unico administrador
    def _criar(self, nome, email, senha, nome_plano) -> UsuarioComum:
        if self._auth.buscar_por_email(validar_email(email)):
            raise EmailJaCadastradoException("Já existe um usuário com esse e-mail.")
        salt, senha_hash = gerar_credenciais(validar_texto_obrigatorio(senha, "senha"))
        usuario = UsuarioComum(nome, email, salt, senha_hash, Plano.por_nome(nome_plano))
        self._usuarios.adicionar(usuario)
        self._usuarios.salvar()
        return usuario

    # O proprio usuario troca de plano pela tela de planos (sem cobranca: RN04* nao implementada).
    # Se o uso passar da nova cota, ele fica somente leitura (regra do UsuarioComum).
    def alterar_plano_proprio(self, usuario, nome_plano):
        if not isinstance(usuario, UsuarioComum):
            raise AcessoNegadoException("Somente usuários comuns possuem plano.")
        usuario.alterar_plano(Plano.por_nome(nome_plano))
        self._usuarios.salvar()

    def alterar_plano(self, admin, usuario_id, nome_plano):
        self._exigir_admin(admin)
        admin.alterar_plano_usuario(self._usuarios.obter(usuario_id), Plano.por_nome(nome_plano))
        self._usuarios.salvar()

    def suspender(self, admin, usuario_id):
        self._exigir_admin(admin)
        admin.suspender_usuario(self._usuarios.obter(usuario_id))
        self._usuarios.salvar()

    def reativar(self, admin, usuario_id):
        self._exigir_admin(admin)
        admin.reativar_usuario(self._usuarios.obter(usuario_id))
        self._usuarios.salvar()

    # RN16: excluir a conta apaga tudo o que era dela
    def excluir(self, admin, usuario_id):
        self._exigir_admin(admin)
        usuario = self._usuarios.obter(usuario_id)
        admin.excluir_usuario(usuario)                     # so usuario comum
        self._arquivos.apagar_conteudo_do_usuario(usuario.id)
        self._comp.remover_do_usuario(usuario.id)
        self._usuarios.remover(usuario.id)
        self._usuarios.salvar()
