from gerenciador.excecoes import AcessoNegadoException, ArquivoSomenteLeituraException, UsuarioNaoEncontradoException
from gerenciador.modelos.compartilhamento import Compartilhamento
from gerenciador.modelos.enums import Permissao, StatusArquivo, StatusCompartilhamento
from gerenciador.modelos.usuariocomum import UsuarioComum

VIGENTES = (StatusCompartilhamento.PENDENTE, StatusCompartilhamento.ATIVO)


class CompartilhamentoService:
    def __init__(self, repo_comp, repo_arquivos, autenticacao):
        self._comp = repo_comp
        self._arquivos = repo_arquivos
        self._auth = autenticacao

    def _vigentes(self, filtro) -> list[Compartilhamento]:
        itens = []
        for c in self._comp.todos():
            c.esta_vigente()                    # marca EXPIRADO se passou da data (RN13)
            if c.status in VIGENTES and filtro(c):
                itens.append(c)
        return itens

    # RN11 a RN14
    def compartilhar(self, dono, arquivo_id: str, email: str, permissao: Permissao,
                     dias: int | None = None) -> Compartilhamento:
        arquivo = self._arquivos.obter(arquivo_id)
        destino = self._auth.buscar_por_email(email)
        if not isinstance(destino, UsuarioComum):
            raise UsuarioNaoEncontradoException("Não existe usuário com esse e-mail.")

        do_dono = self._vigentes(lambda c: c.proprietario_id == dono.id)
        existente = next((c for c in do_dono
                          if c.arquivo_id == arquivo_id and c.destinatario_id == destino.id), None)
        if existente:                           # RN11: atualiza em vez de duplicar
            if arquivo.status is StatusArquivo.ARQUIVADO:
                raise ArquivoSomenteLeituraException(arquivo.nome)
            existente.atualizar_permissao(permissao)
        else:
            existente = Compartilhamento.criar(arquivo, dono.id, destino.id, permissao,
                                               dono.plano, len(do_dono), dias)
            self._comp.adicionar(existente)
        self._comp.salvar()
        return existente

    def do_arquivo(self, arquivo_id: str) -> list[Compartilhamento]:
        return self._vigentes(lambda c: c.arquivo_id == arquivo_id)

    def recebidos(self, usuario) -> list[tuple[Compartilhamento, object]]:
        itens = []
        for c in self._vigentes(lambda c: c.destinatario_id == usuario.id):
            arquivo = self._arquivos.obter(c.arquivo_id)
            if arquivo and arquivo.status in (StatusArquivo.ATIVO, StatusArquivo.ARQUIVADO):
                itens.append((c, arquivo))
        self._comp.salvar()
        return itens

    def _do_usuario(self, comp_id, usuario_id, campo) -> Compartilhamento:
        c = self._comp.obter(comp_id)
        if c is None or getattr(c, campo) != usuario_id:
            raise AcessoNegadoException("Compartilhamento não encontrado.")
        return c

    def aceitar(self, usuario, comp_id):
        try:
            self._do_usuario(comp_id, usuario.id, "destinatario_id").aceitar()
        finally:
            self._comp.salvar()

    def recusar(self, usuario, comp_id):
        self._do_usuario(comp_id, usuario.id, "destinatario_id").recusar()
        self._comp.salvar()

    def revogar(self, dono, comp_id):
        self._do_usuario(comp_id, dono.id, "proprietario_id").revogar()
        self._comp.salvar()

    # None = sem acesso
    def permissao(self, usuario, arquivo) -> Permissao | None:
        if usuario.pode_acessar(arquivo):       # dono (ou administrador)
            return Permissao.EDICAO
        c = next((c for c in self._comp.todos() if c.arquivo_id == arquivo.id
                  and c.destinatario_id == usuario.id and c.esta_vigente()), None)
        return c.permissao if c else None

    # RN16: compartilhamentos feitos ou recebidos por uma conta excluida
    def remover_do_usuario(self, usuario_id: str) -> None:
        for c in self._comp.todos():
            if usuario_id in (c.proprietario_id, c.destinatario_id):
                self._comp.remover(c.id)
        self._comp.salvar()

    def remover_do_arquivo(self, arquivo_id: str) -> None:
        for c in self._comp.todos():
            if c.arquivo_id == arquivo_id:
                self._comp.remover(c.id)
        self._comp.salvar()
