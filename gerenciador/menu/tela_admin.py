# Tela do administrador: usuarios (cadastro, plano, suspensao) e lixeira de todos (RN08)
from datetime import datetime

import customtkinter as ctk

from gerenciador.modelos.plano import PLANOS
from gerenciador.utils.formatacao import formatar_bytes
from gerenciador.menu.dialogos import ESPERA_MS, confirmar, executar, linha, perguntar, texto_vazio


class TelaAdmin(ctk.CTkFrame):
    def __init__(self, master, sistema, admin, ao_sair):
        super().__init__(master, fg_color="transparent")
        self.s = sistema
        self.admin = admin

        topo = ctk.CTkFrame(self, corner_radius=0)
        topo.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(topo, text="Painel do Administrador",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=16, pady=12)
        ctk.CTkLabel(topo, text=admin.email, text_color="gray60").pack(side="left")
        ctk.CTkButton(topo, text="Sair", width=80, fg_color="#9E2A2B", hover_color="#781E1F",
                      command=ao_sair).pack(side="right", padx=16)

        abas = ctk.CTkTabview(self, command=self.atualizar)
        abas.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        aba_usuarios = abas.add("Usuários")
        ctk.CTkButton(aba_usuarios, text="+ Cadastrar usuário", command=self._cadastrar).pack(anchor="e")
        self.lista_usuarios = ctk.CTkScrollableFrame(aba_usuarios, fg_color="transparent")
        self.lista_usuarios.pack(fill="both", expand=True, pady=(6, 0))
        self.lista_lixeira = ctk.CTkScrollableFrame(abas.add("Lixeira de todos"), fg_color="transparent")
        self.lista_lixeira.pack(fill="both", expand=True)
        self._redesenhar()

    def atualizar(self, *_):
        self.after(ESPERA_MS, self._redesenhar)

    def _redesenhar(self):
        for frame in (self.lista_usuarios, self.lista_lixeira):
            for w in frame.winfo_children():
                w.destroy()
        self._desenhar_usuarios()
        self._desenhar_lixeira()

    def _desenhar_usuarios(self):
        usuarios = self.s.usuarios.listar()
        if not usuarios:
            texto_vazio(self.lista_usuarios, "Nenhum usuário cadastrado.")
        for u in usuarios:
            bloqueado = u.bloqueado_ate and u.bloqueado_ate > datetime.now()
            situacao = "Suspenso" if u.suspenso else "Bloqueado (senha)" if bloqueado else "Ativo"
            l = linha(self.lista_usuarios)
            info = ctk.CTkFrame(l, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=8, pady=4)
            ctk.CTkLabel(info, text=f"{u.nome}  —  {situacao}", font=ctk.CTkFont(weight="bold"),
                         anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"{u.email}  •  {formatar_bytes(u.espaco_usado)} de "
                                    f"{formatar_bytes(u.plano.cota_maxima)}"
                                    + ("  •  somente leitura" if u.somente_leitura else ""),
                         text_color="gray60", anchor="w").pack(anchor="w")

            ctk.CTkButton(l, text="Excluir", width=80, fg_color="#9E2A2B",
                          command=lambda u=u: self._excluir_conta(u)).pack(side="right", padx=6)
            if u.suspenso:
                ctk.CTkButton(l, text="Reativar", width=90, fg_color="#2A9D8F", command=lambda u=u: executar(
                    lambda: self.s.usuarios.reativar(self.admin, u.id), self.atualizar)).pack(side="right", padx=6)
            else:
                ctk.CTkButton(l, text="Suspender", width=90, fg_color="gray40", command=lambda u=u: executar(
                    lambda: self.s.usuarios.suspender(self.admin, u.id), self.atualizar)).pack(side="right", padx=6)
            plano = ctk.CTkOptionMenu(l, values=list(PLANOS), width=110, command=lambda nome, u=u: self.after(
                10, executar, lambda: self.s.usuarios.alterar_plano(self.admin, u.id, nome), self.atualizar))
            plano.set(u.plano.nome)
            plano.pack(side="right")
            ctk.CTkLabel(l, text="Plano:").pack(side="right", padx=4)

    def _desenhar_lixeira(self):
        itens = self.s.arquivos.lixeira()
        if not itens:
            texto_vazio(self.lista_lixeira, "Nenhum arquivo na lixeira.")
        for arq in itens:
            l = linha(self.lista_lixeira)
            ctk.CTkLabel(l, text=f"{arq.nome}   (de {self.s.usuario(arq.dono_id).email}  •  "
                                 f"{formatar_bytes(arq.espaco_ocupado)}  •  "
                                 f"na lixeira desde {arq.data_exclusao:%d/%m/%Y})",
                         anchor="w").pack(side="left", padx=8, pady=6)
            ctk.CTkButton(l, text="Excluir definitivamente", width=160, fg_color="#9E2A2B",
                          command=lambda a=arq: self._excluir(a)).pack(side="right", padx=6)

    def _excluir(self, arq):
        if confirmar(f"Excluir '{arq.nome}' para sempre?"):
            executar(lambda: self.s.arquivos.excluir_definitivamente(self.admin, arq.id), self.atualizar)

    def _excluir_conta(self, usuario):
        if confirmar(f"Excluir a conta de {usuario.nome} ({usuario.email})?\n\n"
                     f"Todos os arquivos ({formatar_bytes(usuario.espaco_usado)}), pastas e "
                     "compartilhamentos dessa conta serão apagados. Essa ação não pode ser desfeita."):
            executar(lambda: self.s.usuarios.excluir(self.admin, usuario.id), self.atualizar)

    def _cadastrar(self):
        dados = perguntar(self, "Cadastrar usuário", [
            ("nome", "Nome", "", None), ("email", "E-mail", "", None),
            ("senha", "Senha", "", "senha"), ("plano", "Plano", None, list(PLANOS))])
        if dados:
            executar(lambda: self.s.usuarios.cadastrar(self.admin, dados["nome"], dados["email"],
                                                       dados["senha"], dados["plano"]), self.atualizar)
