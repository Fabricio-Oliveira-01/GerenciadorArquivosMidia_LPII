# Monta repositorios e servicos. As telas so conversam com esta classe.
from pathlib import Path

from gerenciador.modelos.administrador import Administrador
from gerenciador.modelos.arquivo.fabrica import arquivo_from_dict
from gerenciador.modelos.compartilhamento import Compartilhamento
from gerenciador.modelos.pasta import Pasta
from gerenciador.modelos.usuariocomum import UsuarioComum
from gerenciador.persistencia.armazenamento_arquivos import ArmazenamentoArquivos
from gerenciador.persistencia.repositorio_json import RepositorioJson
from gerenciador.seguranca.senha import gerar_credenciais
from gerenciador.servicos.arquivo_service import ArquivoService
from gerenciador.servicos.autenticacao_service import AutenticacaoService
from gerenciador.servicos.compartilhamento_service import CompartilhamentoService
from gerenciador.servicos.usuario_service import UsuarioService

PASTA_DADOS = Path(__file__).resolve().parents[2] / "dados"

ADMIN_PADRAO = ("Administrador", "admin123@gmail.com", "admin123")
USUARIO_PADRAO = ("Usuário Padrão", "usuario123@gmail.com", "usuario123")


def _usuario_from_dict(dados):
    classe = Administrador if dados["perfil"] == "ADMINISTRADOR" else UsuarioComum
    return classe.from_dicts(dados)


class Sistema:
    def __init__(self, pasta_dados=PASTA_DADOS):
        pasta_dados = Path(pasta_dados)
        self.repo_usuarios = RepositorioJson(pasta_dados / "usuarios.json", _usuario_from_dict)
        repo_arquivos = RepositorioJson(pasta_dados / "arquivos.json", arquivo_from_dict)
        repo_pastas = RepositorioJson(pasta_dados / "pastas.json", Pasta.from_dict)
        repo_comp = RepositorioJson(pasta_dados / "compartilhamentos.json", Compartilhamento.from_dict)

        self.autenticacao = AutenticacaoService(self.repo_usuarios)
        self.compartilhamentos = CompartilhamentoService(repo_comp, repo_arquivos, self.autenticacao)
        self.arquivos = ArquivoService(repo_arquivos, repo_pastas, self.repo_usuarios,
                                       self.compartilhamentos,
                                       ArmazenamentoArquivos(pasta_dados / "armazenamento"))
        self.usuarios = UsuarioService(self.repo_usuarios, self.autenticacao, self.arquivos,
                                       self.compartilhamentos)
        self._criar_contas_padrao()
        self.arquivos.limpar_lixeira_expirada()          # RN07

    def _criar_contas_padrao(self):
        for classe, (nome, email, senha) in ((Administrador, ADMIN_PADRAO), (UsuarioComum, USUARIO_PADRAO)):
            if self.autenticacao.buscar_por_email(email) is None:
                salt, senha_hash = gerar_credenciais(senha)
                self.repo_usuarios.adicionar(classe(nome, email, salt, senha_hash))
        self.repo_usuarios.salvar()

    def usuario(self, usuario_id):
        return self.repo_usuarios.obter(usuario_id)
