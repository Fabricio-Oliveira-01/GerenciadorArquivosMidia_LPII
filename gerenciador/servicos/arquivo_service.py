import uuid
from datetime import datetime
from pathlib import Path

from gerenciador.excecoes import AcessoNegadoException, ArquivoInvalidoException, DadoInvalidoException
from gerenciador.modelos.arquivo.audio import Audio
from gerenciador.modelos.arquivo.documento import Documento
from gerenciador.modelos.arquivo.fabrica import arquivo_from_dict
from gerenciador.modelos.arquivo.imagem import Imagem
from gerenciador.modelos.arquivo.video import Video
from gerenciador.modelos.enums import Permissao, StatusArquivo as S
from gerenciador.modelos.pasta import Pasta
from gerenciador.modelos.reproduzivel import Reproduzivel
from gerenciador.modelos.usuariocomum import UsuarioComum
from gerenciador.utils.metadados import ler_audio, ler_documento, ler_imagem, ler_video

EXTENSOES = {
    Imagem: {"png", "jpg", "jpeg", "gif", "bmp", "webp"},
    Video: {"mp4", "m4v", "mov", "avi", "mkv", "webm", "wmv"},
    Audio: {"mp3", "wav", "flac", "ogg", "opus", "m4a", "aac", "wma"},
}                                   # o resto (pdf, docx, zip...) e Documento

# Le do proprio arquivo os dados que a RN02 valida (sem perguntar nada ao usuario)
LEITORES = {Imagem: ler_imagem, Video: ler_video, Audio: ler_audio, Documento: ler_documento}
VISIVEIS = (S.ATIVO, S.ARQUIVADO)


def classe_do_arquivo(caminho):
    ext = Path(caminho).suffix.lower().lstrip(".")
    return next((classe for classe, exts in EXTENSOES.items() if ext in exts), Documento)


class ArquivoService:
    def __init__(self, repo_arquivos, repo_pastas, repo_usuarios, compartilhamentos, armazenamento):
        self._arquivos = repo_arquivos
        self._pastas = repo_pastas
        self._usuarios = repo_usuarios
        self._comp = compartilhamentos
        self._disco = armazenamento          # ArmazenamentoArquivos (copia fisica)

    # ------------------------------------------------------------ auxiliares
    def _obter(self, arquivo_id):
        arquivo = self._arquivos.obter(arquivo_id)
        if arquivo is None:
            raise DadoInvalidoException("Arquivo não encontrado.")
        return arquivo

    def _do_dono(self, usuario, arquivo_id):
        arquivo = self._obter(arquivo_id)
        if arquivo.dono_id != usuario.id:
            raise AcessoNegadoException("Este arquivo pertence a outro usuário.")
        return arquivo

    # RN04: nomes de arquivos e subpastas da mesma pasta (o que esta na lixeira nao conta)
    def nomes_na_pasta(self, dono_id, pasta_id, ignorar_id=None) -> list[str]:
        nomes = [a.nome for a in self._arquivos.todos() if a.dono_id == dono_id
                 and a.pasta_id == pasta_id and a.status in VISIVEIS and a.id != ignorar_id]
        nomes += [p.nome for p in self._pastas.todos() if p.dono_id == dono_id
                  and p.pasta_pai_id == pasta_id and p.id != ignorar_id]
        return nomes

    def _salvar(self) -> None:
        self._arquivos.salvar()
        self._usuarios.salvar()

    def caminho_no_disco(self, arquivo) -> Path:
        return self._disco.localizar(arquivo.caminho_fisico)

    # ------------------------------------------------------------ upload (RN01 a RN04)
    def _construir(self, dono_id, origem: Path, pasta_id):
        classe = classe_do_arquivo(origem)
        valores = LEITORES[classe](origem)             # RN02: dados lidos do proprio arquivo

        id_ = uuid.uuid4().hex
        ext = origem.suffix.lower().lstrip(".")
        comuns = (id_, origem.name, f"{dono_id}/{id_}{origem.suffix.lower()}",   # caminho igual ao do
                  origem.stat().st_size, ext, S.EM_PROCESSAMENTO, None, datetime.now(), None)  # ArmazenamentoArquivos
        extras = {"dono_id": dono_id, "pasta_id": pasta_id}
        if classe is Imagem:
            return Imagem(*comuns, valores["largura"], valores["altura"], **extras)
        if classe is Video:
            return Video(*comuns, valores["duracao_seg"], 0, 0, **extras)
        if classe is Audio:
            return Audio(*comuns, valores["duracao_seg"], valores["bitrate_kbps"], "", 0, **extras)
        return Documento(*comuns, valores["numero_paginas"], ext, **extras)

    def enviar(self, usuario, caminho, pasta_id=None):
        if not isinstance(usuario, UsuarioComum):
            raise AcessoNegadoException("Só usuários comuns enviam arquivos.")
        origem = Path(caminho)
        arquivo = self._construir(usuario.id, origem, pasta_id)
        arquivo.validar_upload(usuario.plano)                                       # RN02 / RN03
        Pasta.garantir_nome_livre(arquivo.nome, self.nomes_na_pasta(usuario.id, pasta_id))  # RN04
        usuario.atualizar_espaco(arquivo.tamanho_bytes)                             # RN01
        try:
            self._disco.guardar(origem, usuario.id, arquivo.id)
            arquivo.concluir_processamento()          # sem antivirus (RN02* nao implementada)
            self._arquivos.adicionar(arquivo)
            self._salvar()
        except Exception:
            usuario.atualizar_espaco(-arquivo.tamanho_bytes)
            self._disco.remover(arquivo.caminho_fisico)
            self._arquivos.remover(arquivo.id)
            raise
        return arquivo

    # ------------------------------------------------------------ consultas
    def listar(self, usuario, pasta_id=None, tipo=None, termo=""):      # tipo: Imagem, Video... (None = todos)
        termo = termo.strip().casefold()
        itens = [a for a in self._arquivos.todos() if a.dono_id == usuario.id and a.pasta_id == pasta_id
                 and a.status in VISIVEIS and termo in a.nome.casefold()
                 and (tipo is None or isinstance(a, tipo))]
        return sorted(itens, key=lambda a: a.nome.casefold())

    def lixeira(self, usuario=None):          # None = de todos (administrador)
        itens = [a for a in self._arquivos.todos() if a.status is S.NA_LIXEIRA
                 and (usuario is None or a.dono_id == usuario.id)]
        return sorted(itens, key=lambda a: a.data_exclusao, reverse=True)

    def abrir(self, usuario, arquivo_id) -> Path:
        arquivo = self._obter(arquivo_id)
        if self._comp.permissao(usuario, arquivo) is None:
            raise AcessoNegadoException("Você não tem acesso a este arquivo.")
        if isinstance(arquivo, Reproduzivel):             # musica e video
            arquivo.reproduzir(usuario)
            self._arquivos.salvar()
        return self.caminho_no_disco(arquivo)

    # ------------------------------------------------------------ pastas (RN04)
    def subpastas(self, usuario, pasta_id=None):
        return sorted((p for p in self._pastas.todos() if p.dono_id == usuario.id
                       and p.pasta_pai_id == pasta_id), key=lambda p: p.nome.casefold())

    def todas_pastas(self, usuario):
        return [p for p in self._pastas.todos() if p.dono_id == usuario.id]

    def pasta_acima(self, pasta_id):
        return self._pastas.obter(pasta_id).pasta_pai_id

    def caminho_pasta(self, pasta_id) -> str:
        partes = []
        while pasta_id:
            pasta = self._pastas.obter(pasta_id)
            partes.insert(0, pasta.nome)
            pasta_id = pasta.pasta_pai_id
        return "/" + "/".join(partes)

    def criar_pasta(self, usuario, nome, pai_id=None):
        nomes = self.nomes_na_pasta(usuario.id, pai_id)
        if pai_id:
            pasta = self._pastas.obter(pai_id).criar_subpasta(nome, nomes, self._pastas.obter)
        else:
            Pasta.garantir_nome_livre(nome, nomes)
            pasta = Pasta(nome, usuario.id)
        self._pastas.adicionar(pasta)
        self._pastas.salvar()
        return pasta

    def remover_pasta(self, usuario, pasta_id):
        itens = len(self.nomes_na_pasta(usuario.id, pasta_id))
        Pasta.validar_remocao(itens, cascata=False)
        self._pastas.remover(pasta_id)
        self._pastas.salvar()

    # Risco 02: Pasta.mover_para recusa mover a pasta para dentro dela mesma ou de uma subpasta
    def mover_pasta(self, usuario, pasta_id, destino_id):
        pasta = self._pastas.obter(pasta_id)
        if pasta is None or pasta.dono_id != usuario.id:
            raise AcessoNegadoException("Esta pasta pertence a outro usuário.")
        destino = self._pastas.obter(destino_id) if destino_id else None
        filhas = lambda pai_id: [p for p in self._pastas.todos() if p.pasta_pai_id == pai_id]
        pasta.mover_para(destino, self.nomes_na_pasta(usuario.id, destino_id, pasta.id), self._pastas.obter, filhas)
        self._pastas.salvar()

    def mover(self, usuario, arquivo_id, destino_id):
        arquivo = self._do_dono(usuario, arquivo_id)
        nomes = self.nomes_na_pasta(usuario.id, destino_id)
        if destino_id:
            self._pastas.obter(destino_id).adicionar_arquivo(arquivo, nomes)   # RN04 + RN05
        else:
            Pasta.garantir_nome_livre(arquivo.nome, nomes)
            arquivo.mover_para_pasta(None)
        self._arquivos.salvar()

    # ------------------------------------------------------------ edicao (RN05 fica no modelo)
    def renomear(self, usuario, arquivo_id, novo_nome):
        arquivo = self._do_dono(usuario, arquivo_id)
        Pasta.garantir_nome_livre(novo_nome, self.nomes_na_pasta(usuario.id, arquivo.pasta_id, arquivo.id))
        arquivo.renomear(novo_nome)
        self._arquivos.salvar()

    def arquivar(self, usuario, arquivo_id):
        self._do_dono(usuario, arquivo_id).arquivar()
        self._arquivos.salvar()

    def desarquivar(self, usuario, arquivo_id):
        self._do_dono(usuario, arquivo_id).desarquivar()
        self._arquivos.salvar()

    # ------------------------------------------------------------ lixeira (RN06 a RN08)
    def mover_para_lixeira(self, usuario, arquivo_id):
        self._do_dono(usuario, arquivo_id).mover_para_lixeira()       # cota continua ocupada (RN07)
        self._arquivos.salvar()

    def restaurar(self, usuario, arquivo_id):
        arquivo = self._do_dono(usuario, arquivo_id)
        if arquivo.pasta_id and self._pastas.obter(arquivo.pasta_id) is None:
            arquivo.voltar_para_raiz()
        nomes, nome = self.nomes_na_pasta(usuario.id, arquivo.pasta_id, arquivo.id), arquivo.nome
        while Pasta.existe_nome_na_pasta(nome, nomes):                   # Risco 03
            nome = "Copia_" + nome
        if not arquivo.prazo_lixeira_expirado() and nome != arquivo.nome:
            arquivo.ajustar_nome_restauracao(nome)
        arquivo.restaurar()                                             # RN06: prazo de 20 dias
        self._arquivos.salvar()

    def _apagar(self, arquivo):
        dono = self._usuarios.obter(arquivo.dono_id)
        dono.atualizar_espaco(-arquivo.espaco_ocupado)                  # libera arquivo + versoes
        arquivo.excluir_definitivamente()
        for caminho in [arquivo.caminho_fisico] + [v.caminho_backup for v in arquivo.versoes]:
            self._disco.remover(caminho)
        self._arquivos.remover(arquivo.id)
        self._comp.remover_do_arquivo(arquivo.id)

    def excluir_definitivamente(self, usuario, arquivo_id):           # usuario ou administrador
        arquivo = self._obter(arquivo_id)
        if not usuario.pode_excluir_definitivamente(arquivo):           # RN08
            raise AcessoNegadoException("Só o dono ou o administrador exclui, e só da lixeira.")
        self._apagar(arquivo)
        self._salvar()

    # RN16: ao excluir a conta, somem os arquivos (com versoes e copias no disco) e as pastas do usuario
    def apagar_conteudo_do_usuario(self, usuario_id):
        for arquivo in [a for a in self._arquivos.todos() if a.dono_id == usuario_id]:
            for caminho in [arquivo.caminho_fisico] + [v.caminho_backup for v in arquivo.versoes]:
                self._disco.remover(caminho)
            self._arquivos.remover(arquivo.id)
        for pasta in [p for p in self._pastas.todos() if p.dono_id == usuario_id]:
            self._pastas.remover(pasta.id)
        self._arquivos.salvar()
        self._pastas.salvar()

    def limpar_lixeira_expirada(self) -> int:                         # RN07: ao iniciar
        vencidos = [a for a in self._arquivos.todos() if a.prazo_lixeira_expirado()]
        for arquivo in vencidos:
            self._apagar(arquivo)
        if vencidos:
            self._salvar()
        return len(vencidos)

    # ------------------------------------------------------------ versoes (RN09 / RN10)
    def nova_versao(self, usuario, arquivo_id, caminho):
        arquivo = self._obter(arquivo_id)
        if self._comp.permissao(usuario, arquivo) is not Permissao.EDICAO:   # dono ou Edicao (RN14)
            raise AcessoNegadoException("Você não tem permissão de edição neste arquivo.")
        dono = self._usuarios.obter(arquivo.dono_id)                       # a cota e do dono
        origem = Path(caminho)
        if origem.suffix.lower().lstrip(".") != arquivo.extensao:
            raise ArquivoInvalidoException(f"A nova versão deve ser um arquivo .{arquivo.extensao}.")
        self._construir(dono.id, origem, None).validar_upload(dono.plano)   # RN02 / RN03

        antes = arquivo.to_dict()
        novo_id = f"{arquivo.id}_{uuid.uuid4().hex[:8]}"
        novo_caminho = f"{dono.id}/{novo_id}{origem.suffix.lower()}"
        self._disco.guardar(origem, dono.id, novo_id)
        try:
            descartadas = arquivo.adicionar_versao(novo_caminho, origem.stat().st_size, dono.plano, usuario.id)
            dono.atualizar_espaco(arquivo.espaco_ocupado - antes["tamanho_bytes"]
                                  - sum(v["tamanho_bytes"] for v in antes["versoes"]))   # RN07
        except Exception:
            self._disco.remover(novo_caminho)
            self._arquivos.adicionar(arquivo_from_dict(antes))      # desfaz
            raise
        for versao in descartadas:                                  # FIFO: some do disco tambem
            self._disco.remover(versao.caminho_backup)
        self._salvar()

    def restaurar_versao(self, usuario, arquivo_id, numero):
        arquivo = self._do_dono(usuario, arquivo_id)
        versao = arquivo.obter_versao(numero)
        base, ponto, ext = arquivo.nome.rpartition(".")
        nome = f"{base or ext} (versão {numero})" + (f".{ext}" if ponto else "")
        while Pasta.existe_nome_na_pasta(nome, self.nomes_na_pasta(usuario.id, arquivo.pasta_id)):
            nome = "Copia_" + nome

        dados = arquivo.to_dict()
        dados.update(id=uuid.uuid4().hex, nome=nome, tamanho_bytes=versao.tamanho_bytes,
                     status=S.ATIVO.name, status_previo=None, data_exclusao=None, versoes=[],
                     data_criacao=datetime.now().isoformat())
        dados["caminho_fisico"] = f"{usuario.id}/{dados['id']}{Path(versao.caminho_backup).suffix}"
        novo = arquivo_from_dict(dados)
        usuario.atualizar_espaco(novo.tamanho_bytes)               # RN10: tambem ocupa espaco
        try:
            self._disco.guardar(self._disco.localizar(versao.caminho_backup), usuario.id, novo.id)
        except Exception:
            usuario.atualizar_espaco(-novo.tamanho_bytes)
            raise
        self._arquivos.adicionar(novo)
        self._salvar()
        return novo
