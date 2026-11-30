# Tela do usuario comum: arquivos/pastas, lixeira e compartilhados com ele (planos abrem em janela)
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk

from gerenciador.modelos.arquivo.audio import Audio
from gerenciador.modelos.arquivo.documento import Documento
from gerenciador.modelos.arquivo.imagem import Imagem
from gerenciador.modelos.arquivo.video import Video
from gerenciador.modelos.constantes import PRAZO_LIXEIRA_DIAS
from gerenciador.modelos.enums import Permissao, StatusArquivo, StatusCompartilhamento
from gerenciador.utils.formatacao import formatar_bytes
from gerenciador.menu.tela_planos import TelaPlanos
from gerenciador.menu.dialogos import (ESPERA_MS, abrir_no_sistema, confirmar, executar, informar, janela,
                                       linha, perguntar, texto_vazio)

COLUNAS = 4
ICONE_PASTA = ("📁", "#B8860B")
ICONES = {Imagem: ("🖼️", "#2B5B84"), Video: ("🎬", "#7B2CBF"), Audio: ("🎵", "#2A9D8F"),
          Documento: ("📄", "#C85A17")}
FILTROS = {"Todos": None, "Fotos": Imagem, "Vídeos": Video, "Músicas": Audio, "Arquivos": Documento}
PERMISSOES = {"Leitura": Permissao.LEITURA, "Edição": Permissao.EDICAO}
ACOES = ["Renomear", "Mover para pasta", "Nova versão", "Versões", "Compartilhar",
         "Arquivar / Desarquivar", "Mover para lixeira"]


def nome_permissao(permissao):
    return "Edição" if permissao is Permissao.EDICAO else "Leitura"


class TelaUsuario(ctk.CTkFrame):
    def __init__(self, master, sistema, usuario, ao_sair):
        super().__init__(master, fg_color="transparent")
        self.s = sistema
        self.usuario = usuario
        self.pasta_atual = None                         # None = raiz

        topo = ctk.CTkFrame(self, corner_radius=0)
        topo.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(topo, text=f"Olá, {usuario.nome}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=16, pady=12)
        ctk.CTkButton(topo, text="Sair", width=80, fg_color="#9E2A2B", command=ao_sair).pack(side="right", padx=16)
        cota = ctk.CTkFrame(topo, fg_color="transparent")
        cota.pack(side="right", padx=16)
        self.texto_cota = ctk.CTkLabel(cota, text="")
        self.texto_cota.pack(anchor="e")
        self.barra_cota = ctk.CTkProgressBar(cota, width=260)
        self.barra_cota.pack()
        ctk.CTkButton(topo, text="⭐ Planos", width=90, fg_color="#7B2CBF",
                      command=self._abrir_planos).pack(side="right")
        self.janela_planos = None

        self.abas = ctk.CTkTabview(self, command=self.atualizar)
        self.abas.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self._montar_aba_arquivos(self.abas.add("Meus arquivos"))
        self.lista_lixeira = ctk.CTkScrollableFrame(self.abas.add("Lixeira"), fg_color="transparent")
        self.lista_lixeira.pack(fill="both", expand=True)
        self.lista_recebidos = ctk.CTkScrollableFrame(self.abas.add("Compartilhados comigo"),
                                                      fg_color="transparent")
        self.lista_recebidos.pack(fill="both", expand=True)
        self._redesenhar()

    def _montar_aba_arquivos(self, aba):
        barra = ctk.CTkFrame(aba, fg_color="transparent")
        barra.pack(fill="x", pady=(0, 6))
        ctk.CTkButton(barra, text="⬆ Voltar", width=80, command=self._subir_pasta).pack(side="left")
        self.texto_caminho = ctk.CTkLabel(barra, text="/", font=ctk.CTkFont(weight="bold"))
        self.texto_caminho.pack(side="left", padx=10)
        ctk.CTkButton(barra, text="+ Enviar arquivo", width=130, command=self._enviar).pack(side="right")
        ctk.CTkButton(barra, text="+ Nova pasta", width=110, command=self._nova_pasta).pack(side="right", padx=6)
        self.busca = ctk.CTkEntry(barra, width=180, placeholder_text="Pesquisar...")
        self.busca.pack(side="right", padx=6)
        self.busca.bind("<KeyRelease>", lambda _e: self._desenhar_arquivos())
        self.filtro = ctk.CTkOptionMenu(barra, values=list(FILTROS), width=120,
                                        command=lambda _v: self._desenhar_arquivos())
        self.filtro.pack(side="right")
        self.lista_arquivos = ctk.CTkScrollableFrame(aba, fg_color="transparent")
        self.lista_arquivos.pack(fill="both", expand=True)

    # ------------------------------------------------------------------ desenho
    def atualizar(self, *_):
        self.after(ESPERA_MS, self._redesenhar)

    def _rodar(self, acao):                             # executa e, se deu certo, redesenha
        return executar(acao, self.atualizar)

    def _redesenhar(self):
        usado, total = self.usuario.espaco_usado, self.usuario.plano.cota_maxima
        proporcao = usado / total                       # soma dos tamanhos / tamanho do plano
        aviso = "  •  SOMENTE LEITURA (acima da cota)" if self.usuario.somente_leitura else ""
        self.texto_cota.configure(text=f"Plano {self.usuario.plano.nome}: {formatar_bytes(usado)} de "
                                       f"{formatar_bytes(total)} ({proporcao:.2%}){aviso}")
        self.barra_cota.set(min(proporcao, 1))
        self.barra_cota.configure(progress_color="#D9534F" if proporcao >= 0.9 else "#3B8ED0")
        self._desenhar_arquivos()
        self._desenhar_lixeira()
        self._desenhar_recebidos()

    @staticmethod
    def _limpar(frame):
        for w in frame.winfo_children():
            w.destroy()

    def _desenhar_arquivos(self):
        self._limpar(self.lista_arquivos)
        self.texto_caminho.configure(text=self.s.arquivos.caminho_pasta(self.pasta_atual))
        pastas = self.s.arquivos.subpastas(self.usuario, self.pasta_atual)
        arquivos = self.s.arquivos.listar(self.usuario, self.pasta_atual,
                                          FILTROS[self.filtro.get()], self.busca.get())
        for coluna in range(COLUNAS):
            self.lista_arquivos.grid_columnconfigure(coluna, weight=1, uniform="caixa")
        if not pastas and not arquivos:
            ctk.CTkLabel(self.lista_arquivos, text="Pasta vazia. Use “+ Enviar arquivo”.",
                         text_color="gray60").grid(row=0, column=0, columnspan=COLUNAS, pady=40)
        caixas = [self._caixa_pasta(p) for p in pastas] + [self._caixa_arquivo(a) for a in arquivos]
        for i, caixa in enumerate(caixas):
            caixa.grid(row=i // COLUNAS, column=i % COLUNAS, padx=6, pady=6, sticky="nsew")

    def _nova_caixa(self, icone_cor, nome, detalhes):
        icone, cor = icone_cor
        caixa = ctk.CTkFrame(self.lista_arquivos, corner_radius=12, border_width=1)
        faixa = ctk.CTkFrame(caixa, height=90, corner_radius=8, fg_color=cor)
        faixa.pack(fill="x", padx=8, pady=(8, 6))
        faixa.pack_propagate(False)
        ctk.CTkLabel(faixa, text=icone, font=ctk.CTkFont(size=38)).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(caixa, text=nome if len(nome) <= 24 else nome[:21] + "...", anchor="w",
                     font=ctk.CTkFont(weight="bold")).pack(fill="x", padx=10)
        ctk.CTkLabel(caixa, text=detalhes, text_color="gray60", anchor="w", justify="left").pack(fill="x", padx=10)
        botoes = ctk.CTkFrame(caixa, fg_color="transparent")
        botoes.pack(side="bottom", fill="x", padx=8, pady=(4, 8))
        return caixa, botoes

    def _caixa_pasta(self, pasta):
        itens = len(self.s.arquivos.nomes_na_pasta(self.usuario.id, pasta.id))
        caixa, botoes = self._nova_caixa(ICONE_PASTA, pasta.nome, f"{itens} item(ns)")
        ctk.CTkButton(botoes, text="Abrir", width=60, command=lambda: self._entrar_pasta(pasta.id)).pack(side="left")
        ctk.CTkButton(botoes, text="Mover", width=60, command=lambda: self._mover_pasta(pasta)).pack(side="left", padx=4)
        ctk.CTkButton(botoes, text="Excluir", width=60, fg_color="gray40",
                      command=lambda: self._rodar(lambda: self.s.arquivos.remover_pasta(self.usuario, pasta.id))
                      ).pack(side="right")
        return caixa

    def _caixa_arquivo(self, arq):
        detalhes = f"{formatar_bytes(arq.tamanho_bytes)}  •  {arq.data_criacao:%d/%m/%Y}"
        if arq.versoes:
            detalhes += f"\n{len(arq.versoes)} versão(ões) de backup"
        if isinstance(arq, Audio):
            detalhes += f"\n{arq.reproducoes} reprodução(ões)"
        if arq.status is StatusArquivo.ARQUIVADO:
            detalhes += "\nARQUIVADO (somente leitura)"
        caixa, botoes = self._nova_caixa(ICONES[type(arq)], arq.nome, detalhes)
        ctk.CTkButton(botoes, text="Abrir", width=60, command=lambda: self._abrir(arq)).pack(side="left")
        # after(): a acao roda depois que o menu fecha, porque ela redesenha a grade
        acoes = ctk.CTkOptionMenu(botoes, values=ACOES, width=110,
                                  command=lambda escolha: self.after(10, self._acao, arq, escolha))
        acoes.set("Ações")
        acoes.pack(side="right")
        return caixa

    def _desenhar_lixeira(self):
        self._limpar(self.lista_lixeira)
        itens = self.s.arquivos.lixeira(self.usuario)
        if not itens:
            texto_vazio(self.lista_lixeira, "A lixeira está vazia.")
        for arq in itens:
            restam = max(0, PRAZO_LIXEIRA_DIAS - (datetime.now() - arq.data_exclusao).days)
            l = linha(self.lista_lixeira)
            ctk.CTkLabel(l, text=f"{arq.nome}   ({formatar_bytes(arq.espaco_ocupado)} ainda na cota  •  "
                                 f"restam {restam} dia(s) para restaurar)").pack(side="left", padx=8, pady=6)
            ctk.CTkButton(l, text="Excluir definitivamente", width=160, fg_color="#9E2A2B",
                          command=lambda a=arq: self._excluir(a)).pack(side="right", padx=6)
            ctk.CTkButton(l, text="Restaurar", width=90,
                          command=lambda a=arq: self._rodar(lambda: self.s.arquivos.restaurar(self.usuario, a.id))
                          ).pack(side="right")

    def _desenhar_recebidos(self):
        self._limpar(self.lista_recebidos)
        itens = self.s.compartilhamentos.recebidos(self.usuario)
        if not itens:
            texto_vazio(self.lista_recebidos, "Nada foi compartilhado com você.")
        comp_svc = self.s.compartilhamentos
        for comp, arq in itens:
            l = linha(self.lista_recebidos)
            ctk.CTkLabel(l, text=f"{arq.nome}   (de {self.s.usuario(comp.proprietario_id).email}  •  "
                                 f"{nome_permissao(comp.permissao)}  •  {comp.status.name.title()}  •  "
                                 f"vale até {comp.data_expiracao:%d/%m/%Y})").pack(side="left", padx=8, pady=6)
            if comp.status is StatusCompartilhamento.PENDENTE:
                ctk.CTkButton(l, text="Recusar", width=80, fg_color="gray40",
                              command=lambda c=comp: self._rodar(lambda: comp_svc.recusar(self.usuario, c.id))
                              ).pack(side="right", padx=6)
                ctk.CTkButton(l, text="Aceitar", width=80,
                              command=lambda c=comp: self._rodar(lambda: comp_svc.aceitar(self.usuario, c.id))
                              ).pack(side="right")
                continue
            if comp.permissao is Permissao.EDICAO:
                ctk.CTkButton(l, text="Nova versão", width=100,
                              command=lambda a=arq: self._nova_versao(a)).pack(side="right", padx=6)
            ctk.CTkButton(l, text="Abrir", width=70, command=lambda a=arq: self._abrir(a)).pack(side="right")

    def _abrir_planos(self):
        if self.janela_planos is not None and self.janela_planos.winfo_exists():
            self.janela_planos.lift()
            return
        self.janela_planos = janela(self, "Planos", "780x460")
        planos = TelaPlanos(self.janela_planos, self.s, self.usuario,
                            ao_alterar=lambda: (self.atualizar(), planos.after(ESPERA_MS, planos.desenhar)))
        planos.pack(fill="both", expand=True, padx=16, pady=16)

    # ------------------------------------------------------------------ pastas
    def _entrar_pasta(self, pasta_id):
        self.pasta_atual = pasta_id
        self.after(ESPERA_MS, self._desenhar_arquivos)

    def _subir_pasta(self):
        if self.pasta_atual:
            self._entrar_pasta(self.s.arquivos.pasta_acima(self.pasta_atual))

    def _nova_pasta(self):
        dados = perguntar(self, "Nova pasta", [("nome", "Nome da pasta", "", None)])
        if dados:
            self._rodar(lambda: self.s.arquivos.criar_pasta(self.usuario, dados["nome"], self.pasta_atual))

    # ------------------------------------------------------------------ arquivos
    # Os dados que a RN02 valida (dimensoes, duracao, bitrate, paginas) sao lidos do proprio arquivo
    def _enviar(self):
        caminho = filedialog.askopenfilename(title="Escolha o arquivo")
        if caminho:
            self._rodar(lambda: self.s.arquivos.enviar(self.usuario, caminho, self.pasta_atual))

    def _nova_versao(self, arq):
        caminho = filedialog.askopenfilename(title=f"Nova versão de {arq.nome} (.{arq.extensao})")
        if caminho and self._rodar(lambda: self.s.arquivos.nova_versao(self.usuario, arq.id, caminho)):
            informar("Nova versão salva. A anterior virou backup.")

    def _abrir(self, arq):
        caminho = executar(lambda: self.s.arquivos.abrir(self.usuario, arq.id), self.atualizar)  # conta reproducao
        if caminho:
            executar(lambda: abrir_no_sistema(caminho))

    def _excluir(self, arq):
        if confirmar(f"Excluir '{arq.nome}' para sempre? As versões também serão apagadas."):
            self._rodar(lambda: self.s.arquivos.excluir_definitivamente(self.usuario, arq.id))

    def _destinos(self):
        destinos = {"/ (raiz)": None}
        for pasta in self.s.arquivos.todas_pastas(self.usuario):
            destinos[self.s.arquivos.caminho_pasta(pasta.id)] = pasta.id
        return destinos

    def _mover_pasta(self, pasta):
        destinos = self._destinos()
        dados = perguntar(self, "Mover pasta", [("destino", "Pasta de destino", None, sorted(destinos))])
        if dados:
            self._rodar(lambda: self.s.arquivos.mover_pasta(self.usuario, pasta.id, destinos[dados["destino"]]))

    def _acao(self, arq, escolha):
        svc, u = self.s.arquivos, self.usuario
        if escolha == "Renomear":
            dados = perguntar(self, "Renomear", [("nome", "Novo nome", arq.nome, None)])
            if dados:
                self._rodar(lambda: svc.renomear(u, arq.id, dados["nome"]))
        elif escolha == "Mover para pasta":
            destinos = self._destinos()
            dados = perguntar(self, "Mover", [("destino", "Pasta de destino", None, sorted(destinos))])
            if dados:
                self._rodar(lambda: svc.mover(u, arq.id, destinos[dados["destino"]]))
        elif escolha == "Nova versão":
            self._nova_versao(arq)
        elif escolha == "Versões":
            self._janela_versoes(arq)
        elif escolha == "Compartilhar":
            self._janela_compartilhar(arq)
        elif escolha == "Arquivar / Desarquivar":
            if arq.status is StatusArquivo.ARQUIVADO:
                self._rodar(lambda: svc.desarquivar(u, arq.id))
            else:
                self._rodar(lambda: svc.arquivar(u, arq.id))
        elif escolha == "Mover para lixeira":
            self._rodar(lambda: svc.mover_para_lixeira(u, arq.id))
        self._desenhar_arquivos()                      # volta o menu para "Acoes"

    # ------------------------------------------------------------------ janelas
    def _email_de(self, usuario_id):
        usuario = self.s.usuario(usuario_id)
        return usuario.email if usuario else "(conta excluída)"

    def _janela_versoes(self, arq):
        j = janela(self, f"Versões de {arq.nome}", "560x360")
        ctk.CTkLabel(j, text=f"Backups guardados (limite do plano: {self.usuario.plano.limite_versoes})",
                     font=ctk.CTkFont(weight="bold")).pack(pady=10)
        lista = ctk.CTkScrollableFrame(j)
        lista.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        if not arq.versoes:
            texto_vazio(lista, "Nenhuma versão antiga ainda. Use “Nova versão”.")

        def restaurar(numero):                          # RN10: vira um arquivo novo
            novo = self._rodar(lambda: self.s.arquivos.restaurar_versao(self.usuario, arq.id, numero))
            if novo:
                informar(f"Criado o arquivo '{novo.nome}'.")
                j.destroy()

        for v in reversed(arq.versoes):
            l = linha(lista)
            ctk.CTkLabel(l, text=f"Versão {v.numero_versao}  •  {formatar_bytes(v.tamanho_bytes)}  •  "
                                 f"por {self._email_de(v.autor_id)}  •  {v.data_criacao:%d/%m/%Y %H:%M}"
                         ).pack(side="left", padx=8, pady=6)
            ctk.CTkButton(l, text="Restaurar como novo arquivo", width=190,
                          command=lambda n=v.numero_versao: restaurar(n)).pack(side="right", padx=6)

    def _janela_compartilhar(self, arq):
        j = janela(self, f"Compartilhamentos de {arq.nome}", "600x400")
        lista = ctk.CTkScrollableFrame(j, label_text="Compartilhamentos vigentes")

        def desenhar():
            self._limpar(lista)
            for c in self.s.compartilhamentos.do_arquivo(arq.id):
                l = linha(lista)
                ctk.CTkLabel(l, text=f"{self.s.usuario(c.destinatario_id).email}  •  {nome_permissao(c.permissao)}"
                                     f"  •  {c.status.name.title()}  •  até {c.data_expiracao:%d/%m/%Y}"
                             ).pack(side="left", padx=8, pady=6)
                ctk.CTkButton(l, text="Revogar", width=80, fg_color="#9E2A2B", command=lambda c=c: executar(
                    lambda: self.s.compartilhamentos.revogar(self.usuario, c.id),
                    lambda: j.after(ESPERA_MS, desenhar))).pack(side="right", padx=6)

        def novo():
            dados = perguntar(j, "Compartilhar", [("email", "E-mail do destinatário", "", None),
                                                 ("permissao", "Permissão", None, list(PERMISSOES)),
                                                 ("dias", "Validade em dias (vazio = 7)", "", None)])
            if not dados:
                return
            if dados["dias"] and not dados["dias"].isdigit():
                messagebox.showerror("Não foi possível", "Informe a validade em dias (número inteiro).")
                return
            executar(lambda: self.s.compartilhamentos.compartilhar(
                self.usuario, arq.id, dados["email"], PERMISSOES[dados["permissao"]],
                int(dados["dias"]) if dados["dias"] else None), desenhar)

        ctk.CTkButton(j, text="+ Compartilhar", command=novo).pack(anchor="e", padx=12, pady=(12, 0))
        lista.pack(fill="both", expand=True, padx=12, pady=12)
        desenhar()
