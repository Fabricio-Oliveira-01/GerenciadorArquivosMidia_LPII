# Testes das regras de negocio do README, usando os servicos de verdade.
# Rodar na raiz do projeto:  python -m unittest discover testes -v
import shutil
import struct
import tempfile
import threading
import unittest
import wave
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image
from pypdf import PdfWriter

from gerenciador.excecoes import (
    AcessoNegadoException, ArquivoInvalidoException, ArquivoSomenteLeituraException,
    CotaExcedidaException, CredenciaisInvalidasException, LimiteCompartilhamentoException,
    NomeDuplicadoException, PastaCiclicaException, PastaNaoVaziaException,
    PrazoRestauracaoExpiradoException, SistemaException, UsuarioBloqueadoException,
    UsuarioSuspensoException,
)
from gerenciador.modelos.arquivo.documento import Documento
from gerenciador.modelos.constantes import GB, MB
from gerenciador.modelos.enums import Perfil, Permissao, StatusCompartilhamento
from gerenciador.modelos.plano import PREMIUM
from gerenciador.servicos.sistema import Sistema

ADM, COMUM = Perfil.ADMINISTRADOR, Perfil.USUARIO_COMUM


def criar(caminho, largura=10, altura=10, segundos=1, taxa=8000, paginas=1, extra=0):
    """Cria um arquivo real, do tipo indicado pela extensao, para o sistema ler os dados da RN02."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    ext = caminho.suffix.lower()
    if ext in (".png", ".jpg", ".gif", ".bmp"):
        Image.new("RGB", (largura, altura)).save(caminho)
    elif ext == ".wav":                                   # mono, 8 bits: bitrate = taxa * 8 bps
        with wave.open(str(caminho), "wb") as w:
            w.setnchannels(1); w.setsampwidth(1); w.setframerate(taxa)
            w.writeframes(b"\x80" * (taxa * segundos))
    elif ext == ".mp4":                                   # so o cabecalho com a duracao (mvhd)
        mvhd = b"mvhd" + b"\0" * 12 + struct.pack(">II", 1000, segundos * 1000)
        caminho.write_bytes(struct.pack(">I", len(mvhd) + 4) + mvhd)
    elif ext == ".pdf":
        escritor = PdfWriter()
        for _ in range(paginas):
            escritor.add_blank_page(100, 100)
        escritor.write(caminho)
    else:
        caminho.write_bytes(b"x" * 100)
    if extra:                                             # deixa o arquivo maior sem mudar o conteudo lido
        with open(caminho, "ab") as f:
            f.write(b"\0" * extra)
    return caminho


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.s = Sistema(self.tmp / "dados")
        self.u = self.s.autenticacao.entrar("usuario123@gmail.com", "usuario123", COMUM)
        self.adm = self.s.autenticacao.entrar("admin123@gmail.com", "admin123", ADM)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def arquivo(self, nome="foto.png", **kw):
        return criar(self.tmp / "origem" / nome, **kw)

    def enviar(self, nome="foto.png", pasta_id=None, **kw):
        return self.s.arquivos.enviar(self.u, self.arquivo(nome, **kw), pasta_id)

    def outro_usuario(self):
        return self.s.usuarios.cadastrar(self.adm, "Maria", "maria@gmail.com", "123")

    def reiniciar(self):
        self.s = Sistema(self.tmp / "dados")
        self.u = self.s.usuario(self.u.id)


class TestLogin(Base):
    def test_cada_perfil_so_entra_no_seu_login(self):
        self.assertEqual(self.u.get_perfil(), COMUM)
        self.assertEqual(self.adm.get_perfil(), ADM)
        with self.assertRaises(CredenciaisInvalidasException):
            self.s.autenticacao.entrar("admin123@gmail.com", "admin123", COMUM)
        with self.assertRaises(CredenciaisInvalidasException):
            self.s.autenticacao.entrar("usuario123@gmail.com", "usuario123", ADM)

    def test_senha_nao_fica_em_texto_puro(self):
        texto = (self.tmp / "dados" / "usuarios.json").read_text(encoding="utf-8")
        self.assertNotIn('"usuario123"', texto)

    def test_rn15_risco01_tres_erros_bloqueiam_e_persistem(self):
        for _ in range(2):
            with self.assertRaises(CredenciaisInvalidasException):
                self.s.autenticacao.entrar("usuario123@gmail.com", "errada", COMUM)
        with self.assertRaises(UsuarioBloqueadoException):
            self.s.autenticacao.entrar("usuario123@gmail.com", "errada", COMUM)
        self.reiniciar()
        with self.assertRaises(UsuarioBloqueadoException):        # nem a senha certa entra
            self.s.autenticacao.entrar("usuario123@gmail.com", "usuario123", COMUM)
        self.u.bloqueado_ate = datetime.now() - timedelta(seconds=1)   # passaram os 5 min
        self.s.autenticacao.entrar("usuario123@gmail.com", "usuario123", COMUM)

    def test_admin_suspende_e_reativa(self):
        self.s.usuarios.suspender(self.adm, self.u.id)
        with self.assertRaises(UsuarioSuspensoException):
            self.s.autenticacao.entrar("usuario123@gmail.com", "usuario123", COMUM)
        self.s.usuarios.reativar(self.adm, self.u.id)
        self.s.autenticacao.entrar("usuario123@gmail.com", "usuario123", COMUM)


class TestContas(Base):
    def test_usuario_cria_a_propria_conta(self):
        nova = self.s.usuarios.registrar("Ana", "ana@gmail.com", "abc123", "abc123")
        self.assertEqual(nova.plano.nome, "Gratuito")
        self.assertIs(self.s.autenticacao.entrar("ana@gmail.com", "abc123", COMUM), nova)
        with self.assertRaises(SistemaException):                         # e-mail ja usado
            self.s.usuarios.registrar("Outra", "ANA@gmail.com", "x", "x")
        with self.assertRaises(SistemaException):                         # confirmacao diferente
            self.s.usuarios.registrar("Bia", "bia@gmail.com", "abc", "abd")

    def test_rn16_excluir_conta_apaga_tudo_dela(self):
        m = self.outro_usuario()
        arq_m = self.s.arquivos.enviar(m, self.arquivo("dela.png"))
        self.s.arquivos.nova_versao(m, arq_m.id, self.arquivo("dela2.png", extra=5))
        self.s.arquivos.criar_pasta(m, "Fotos")
        meu = self.enviar()
        self.s.compartilhamentos.compartilhar(self.u, meu.id, "maria@gmail.com", Permissao.LEITURA)
        self.s.compartilhamentos.compartilhar(m, arq_m.id, "usuario123@gmail.com", Permissao.LEITURA)
        pasta_m = self.tmp / "dados" / "armazenamento" / m.id

        self.s.usuarios.excluir(self.adm, m.id)
        self.reiniciar()
        self.assertIsNone(self.s.autenticacao.buscar_por_email("maria@gmail.com"))
        self.assertEqual(list(pasta_m.iterdir()), [])                      # arquivo + backup apagados
        self.assertEqual(self.s.compartilhamentos.do_arquivo(meu.id), [])  # o que ela recebeu
        self.assertEqual(self.s.compartilhamentos.recebidos(self.u), [])   # o que ela compartilhou
        self.assertEqual(len(self.s.arquivos.listar(self.u)), 1)           # o resto fica igual

    def test_rn16_quem_pode_excluir(self):
        with self.assertRaises(AcessoNegadoException):                    # usuario comum nao exclui
            self.s.usuarios.excluir(self.u, self.u.id)
        with self.assertRaises(SistemaException):                         # o administrador nao e excluido
            self.s.usuarios.excluir(self.adm, self.adm.id)


class TestUpload(Base):
    def test_rn01_cota_soma_os_tamanhos_e_persiste(self):
        a = self.enviar("a.png")
        b = self.enviar("b.png", extra=500)
        self.assertEqual(self.u.espaco_usado, a.tamanho_bytes + b.tamanho_bytes)
        self.reiniciar()
        self.assertEqual(len(self.s.arquivos.listar(self.u)), 2)
        self.assertTrue(self.s.arquivos.abrir(self.u, a.id).is_file())

    def test_rn01_cota_excedida(self):
        self.u._espaco_usado = 10 * GB - 50
        with self.assertRaises(CotaExcedidaException):
            self.enviar()
        self.assertEqual(self.s.arquivos.listar(self.u), [])

    def test_cota_dois_envios_ao_mesmo_tempo(self):
        self.u._espaco_usado = 5 * GB                       # sobram 5GB; cada envio pede 3GB
        resultados, largada = [], threading.Barrier(2)

        def enviar():
            largada.wait()                                  # as duas threads comecam juntas
            try:
                self.u.atualizar_espaco(3 * GB)
                resultados.append("ok")
            except CotaExcedidaException:
                resultados.append("recusado")
        threads = [threading.Thread(target=enviar) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(resultados), ["ok", "recusado"])
        self.assertEqual(self.u.espaco_usado, 8 * GB)

    def test_rn02_dados_lidos_do_proprio_arquivo(self):
        with self.assertRaises(ArquivoInvalidoException):
            self.enviar("g.png", largura=8001, altura=1)                   # imagem acima de 8000 px
        with self.assertRaises(ArquivoInvalidoException):
            self.enviar("d.pdf", paginas=301)                              # documento acima de 300 paginas
        with self.assertRaises(ArquivoInvalidoException):
            self.enviar("m.wav", taxa=4000)                                # 32 kbps < 64
        with self.assertRaises(ArquivoInvalidoException):
            self.enviar("v.mp4", segundos=31 * 60)                         # 31 min no Gratuito
        self.assertEqual(self.enviar("ok.wav", taxa=8000).duracao_seg, 1)  # 64 kbps passa
        self.assertEqual(self.enviar("relatorio.pdf", paginas=3)._numero_paginas, 3)
        self.s.usuarios.alterar_plano(self.adm, self.u.id, "Premium")
        self.assertEqual(self.enviar("v.mp4", segundos=240 * 60).duracao_seg, 240 * 60)

    def test_arquivo_ilegivel_e_recusado_sem_perguntar(self):
        for nome in ("quebrada.png", "quebrado.wav", "filme.avi", "vazio.mp4"):
            caminho = self.tmp / "origem" / nome
            caminho.parent.mkdir(exist_ok=True)
            caminho.write_bytes(b"" if nome == "vazio.mp4" else b"lixo")
            with self.assertRaises(ArquivoInvalidoException):
                self.s.arquivos.enviar(self.u, caminho)
        self.assertEqual(self.u.espaco_usado, 0)
        self.assertIsInstance(self.enviar("backup.zip"), Documento)       # sem paginas: entra direto

    def test_rn03_tamanho_maximo_por_plano(self):
        with self.assertRaises(ArquivoInvalidoException):
            self.enviar("grande.zip", extra=200 * MB)

    def test_rn04_nome_unico_na_pasta_arquivos_e_subpastas(self):
        self.enviar("Foto.png")
        with self.assertRaises(NomeDuplicadoException):
            self.enviar("foto.PNG")
        with self.assertRaises(NomeDuplicadoException):
            self.s.arquivos.criar_pasta(self.u, "FOTO.png")
        p = self.s.arquivos.criar_pasta(self.u, "Viagem")
        self.enviar("foto.png", pasta_id=p.id)                              # em outra pasta pode
        with self.assertRaises(NomeDuplicadoException):
            self.s.arquivos.criar_pasta(self.u, "viagem")

    def test_pastas_mover_e_remover(self):
        a = self.enviar()
        p = self.s.arquivos.criar_pasta(self.u, "Fotos")
        sub = self.s.arquivos.criar_pasta(self.u, "2025", p.id)
        self.s.arquivos.mover(self.u, a.id, sub.id)
        self.assertEqual(self.s.arquivos.caminho_pasta(sub.id), "/Fotos/2025")
        with self.assertRaises(PastaNaoVaziaException):
            self.s.arquivos.remover_pasta(self.u, sub.id)
        self.s.arquivos.mover(self.u, a.id, None)
        self.s.arquivos.remover_pasta(self.u, sub.id)

    def test_risco02_pasta_nao_vai_para_dentro_dela_mesma(self):
        fotos = self.s.arquivos.criar_pasta(self.u, "Fotos")
        sub = self.s.arquivos.criar_pasta(self.u, "2025", fotos.id)
        sub2 = self.s.arquivos.criar_pasta(self.u, "Amazonas", sub.id)
        for destino in (fotos, sub2):
            with self.assertRaises(PastaCiclicaException):
                self.s.arquivos.mover_pasta(self.u, fotos.id, destino.id)
        self.s.arquivos.mover_pasta(self.u, sub2.id, None)                  # para a raiz pode
        self.assertEqual(self.s.arquivos.caminho_pasta(sub2.id), "/Amazonas")


class TestPlanos(Base):
    def test_beneficios_vem_das_regras(self):
        self.assertIn("Arquivos de até 200 MB", self.u.plano.beneficios())          # RN03
        self.assertIn("Até 30 compartilhamentos ativos", PREMIUM.beneficios())      # RN12
        self.assertIn("Vídeos de até 240 minutos", PREMIUM.beneficios())            # RN02

    def test_usuario_troca_o_proprio_plano(self):
        self.s.usuarios.alterar_plano_proprio(self.u, "Premium")
        self.reiniciar()
        self.assertEqual(self.u.plano.nome, "Premium")
        self.u._espaco_usado = 15 * GB                                    # acima dos 10 GB do Gratuito
        self.s.usuarios.alterar_plano_proprio(self.u, "Gratuito")
        self.assertTrue(self.u.somente_leitura)
        with self.assertRaises(SistemaException):                         # admin nao tem plano
            self.s.usuarios.alterar_plano_proprio(self.adm, "Premium")


class TestEstados(Base):
    def test_rn05_arquivado_somente_leitura(self):
        a = self.enviar()
        p = self.s.arquivos.criar_pasta(self.u, "P")
        self.outro_usuario()
        self.s.arquivos.arquivar(self.u, a.id)
        for acao in (lambda: self.s.arquivos.renomear(self.u, a.id, "x.png"),
                     lambda: self.s.arquivos.mover(self.u, a.id, p.id),
                     lambda: self.s.arquivos.nova_versao(self.u, a.id, self.arquivo("n.png")),
                     lambda: self.s.compartilhamentos.compartilhar(self.u, a.id, "maria@gmail.com",
                                                                   Permissao.LEITURA)):
            with self.assertRaises(ArquivoSomenteLeituraException):
                acao()
        self.s.arquivos.desarquivar(self.u, a.id)
        self.s.arquivos.renomear(self.u, a.id, "x.png")

    def test_rn06_rn07_lixeira(self):
        a = self.enviar()
        self.s.arquivos.mover_para_lixeira(self.u, a.id)
        self.assertEqual(self.u.espaco_usado, a.tamanho_bytes)            # continua na cota
        self.assertEqual(self.s.arquivos.listar(self.u), [])
        self.s.arquivos.restaurar(self.u, a.id)
        self.s.arquivos.mover_para_lixeira(self.u, a.id)
        a._data_exclusao = datetime.now() - timedelta(days=21)
        with self.assertRaises(PrazoRestauracaoExpiradoException):
            self.s.arquivos.restaurar(self.u, a.id)
        self.s.repo_usuarios.salvar()
        self.s.arquivos._arquivos.salvar()
        fisico = self.s.arquivos.caminho_no_disco(a)
        self.reiniciar()                                                  # ao iniciar, apaga
        self.assertEqual(self.s.arquivos.lixeira(), [])
        self.assertEqual(self.u.espaco_usado, 0)
        self.assertFalse(fisico.exists())

    def test_risco03_restaurar_com_nome_tomado(self):
        a = self.enviar()
        self.s.arquivos.mover_para_lixeira(self.u, a.id)
        self.enviar()
        self.s.arquivos.restaurar(self.u, a.id)
        self.assertEqual(a.nome, "Copia_foto.png")

    def test_rn08_exclusao_definitiva(self):
        a = self.enviar()
        with self.assertRaises(AcessoNegadoException):                   # fora da lixeira
            self.s.arquivos.excluir_definitivamente(self.u, a.id)
        self.s.arquivos.mover_para_lixeira(self.u, a.id)
        with self.assertRaises(AcessoNegadoException):                   # outro usuario
            self.s.arquivos.excluir_definitivamente(self.outro_usuario(), a.id)
        self.s.arquivos.excluir_definitivamente(self.adm, a.id)          # administrador pode
        self.assertEqual(self.u.espaco_usado, 0)


class TestVersoes(Base):
    def test_rn09_fifo_e_cota(self):
        a = self.enviar()
        for i in range(1, 6):
            self.s.arquivos.nova_versao(self.u, a.id, self.arquivo("n.png", extra=i))
        self.assertEqual([v.numero_versao for v in a.versoes], [3, 4, 5])  # limite 3 no Gratuito
        self.assertEqual(self.u.espaco_usado, a.espaco_ocupado)
        no_disco = list((self.tmp / "dados" / "armazenamento" / self.u.id).iterdir())
        self.assertEqual(len(no_disco), 4)                                 # atual + 3 backups

    def test_rn10_restaurar_versao_cria_arquivo_novo(self):
        a = self.enviar()
        original = self.s.arquivos.caminho_no_disco(a).read_bytes()
        self.s.arquivos.nova_versao(self.u, a.id, self.arquivo("n.png", extra=999))
        uso = self.u.espaco_usado
        novo = self.s.arquivos.restaurar_versao(self.u, a.id, 1)
        self.assertEqual(novo.nome, "foto (versão 1).png")
        self.assertEqual(self.s.arquivos.caminho_no_disco(novo).read_bytes(), original)
        self.assertEqual(len(a.versoes), 1)
        self.assertEqual(self.u.espaco_usado, uso + novo.tamanho_bytes)      # o novo tambem ocupa

    def test_versao_sem_cota_nao_muda_nada(self):
        a = self.enviar()
        self.u._espaco_usado = 10 * GB - 10
        with self.assertRaises(CotaExcedidaException):
            self.s.arquivos.nova_versao(self.u, a.id, self.arquivo("n.png", extra=500))
        a = self.s.arquivos._obter(a.id)
        self.assertEqual(a.versoes, [])
        self.assertEqual(len(list((self.tmp / "dados" / "armazenamento" / self.u.id).iterdir())), 1)


class TestCompartilhamento(Base):
    def setUp(self):
        super().setUp()
        self.a = self.enviar()
        self.m = self.outro_usuario()
        self.c = self.s.compartilhamentos

    def test_rn11_regras(self):
        with self.assertRaises(SistemaException):                         # consigo mesmo
            self.c.compartilhar(self.u, self.a.id, "usuario123@gmail.com", Permissao.LEITURA)
        with self.assertRaises(SistemaException):                         # nao e o dono
            self.c.compartilhar(self.m, self.a.id, "usuario123@gmail.com", Permissao.LEITURA)
        c1 = self.c.compartilhar(self.u, self.a.id, "maria@gmail.com", Permissao.LEITURA)
        c2 = self.c.compartilhar(self.u, self.a.id, "maria@gmail.com", Permissao.EDICAO)
        self.assertIs(c1, c2)                                             # atualiza, nao duplica
        self.assertEqual(len(self.c.do_arquivo(self.a.id)), 1)

    def test_rn12_limite_gratuito(self):
        for i in range(8):
            self.c.compartilhar(self.u, self.enviar(f"{i}.png").id, "maria@gmail.com", Permissao.LEITURA)
        with self.assertRaises(LimiteCompartilhamentoException):
            self.c.compartilhar(self.u, self.a.id, "maria@gmail.com", Permissao.LEITURA)

    def test_rn13_validade(self):
        c = self.c.compartilhar(self.u, self.a.id, "maria@gmail.com", Permissao.LEITURA)
        self.assertAlmostEqual((c.data_expiracao - datetime.now()).days, 6, delta=1)   # 7 dias
        c._data_expiracao = datetime.now() - timedelta(seconds=1)
        self.assertEqual(self.c.recebidos(self.m), [])
        self.assertIs(c.status, StatusCompartilhamento.EXPIRADO)

    def test_rn14_leitura_e_edicao(self):
        c = self.c.compartilhar(self.u, self.a.id, "maria@gmail.com", Permissao.LEITURA, dias=3)
        with self.assertRaises(AcessoNegadoException):                    # ainda pendente
            self.s.arquivos.abrir(self.m, self.a.id)
        self.c.aceitar(self.m, c.id)
        self.s.arquivos.abrir(self.m, self.a.id)
        with self.assertRaises(AcessoNegadoException):                    # so leitura
            self.s.arquivos.nova_versao(self.m, self.a.id, self.arquivo("n.png"))
        self.c.compartilhar(self.u, self.a.id, "maria@gmail.com", Permissao.EDICAO)
        self.s.arquivos.nova_versao(self.m, self.a.id, self.arquivo("n.png", extra=7))
        self.assertEqual(self.u.espaco_usado, self.a.espaco_ocupado)       # a cota e do dono
        self.c.revogar(self.u, c.id)
        with self.assertRaises(AcessoNegadoException):
            self.s.arquivos.abrir(self.m, self.a.id)


class TestPersistencia(Base):
    def test_json_truncado_volta_do_bak(self):
        self.enviar("a.png")
        self.enviar("b.png")
        (self.tmp / "dados" / "arquivos.json").write_text("[{", encoding="utf-8")
        self.reiniciar()
        self.assertEqual(len(self.s.arquivos.listar(self.u)), 1)


if __name__ == "__main__":
    unittest.main()
