# Login do usuario (padrao) e do administrador, trocados pelo botao do canto inferior
import customtkinter as ctk

from gerenciador.excecoes import SistemaException
from gerenciador.modelos.enums import Perfil
from gerenciador.menu.dialogos import executar, informar, perguntar

MODOS = {
    Perfil.USUARIO_COMUM: {"selo": "LOGIN DO USUÁRIO", "cor": "#1F6AA5", "hover": "#144870",
                           "subtitulo": "Entre com seu e-mail e senha para acessar seus arquivos",
                           "botao": "Entrar", "canto": "🔒  Acesso do Administrador"},
    Perfil.ADMINISTRADOR: {"selo": "LOGIN DO ADMINISTRADOR", "cor": "#9E2A2B", "hover": "#781E1F",
                           "subtitulo": "Área restrita à administração do sistema",
                           "botao": "Entrar como Administrador", "canto": "👤  Voltar ao login do usuário"},
}


class TelaLogin(ctk.CTkFrame):
    def __init__(self, master, sistema, ao_entrar):
        super().__init__(master, fg_color="transparent")
        self._sistema = sistema
        self._ao_entrar = ao_entrar
        self.perfil = Perfil.USUARIO_COMUM

        card = ctk.CTkFrame(self, corner_radius=14)
        card.place(relx=0.5, rely=0.5, anchor="center")
        self.selo = ctk.CTkLabel(card, text="", text_color="white", corner_radius=6, padx=10,
                                 font=ctk.CTkFont(size=11, weight="bold"))
        self.selo.pack(pady=(26, 10))
        ctk.CTkLabel(card, text="Gerenciador de Arquivos e Mídia",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(padx=40, pady=(0, 4))
        self.subtitulo = ctk.CTkLabel(card, text="", text_color="gray60")
        self.subtitulo.pack(pady=(0, 20))

        self.email = ctk.CTkEntry(card, width=300, height=38, placeholder_text="E-mail")
        self.email.pack(pady=6)
        self.senha = ctk.CTkEntry(card, width=300, height=38, placeholder_text="Senha", show="•")
        self.senha.pack(pady=6)
        self.botao = ctk.CTkButton(card, text="", width=300, height=40, command=self._entrar)
        self.botao.pack(pady=(14, 6))
        self.erro = ctk.CTkLabel(card, text="", text_color="#E06C6C", wraplength=300)
        self.erro.pack(pady=(0, 24))
        # So no login do usuario: o administrador nao cria a propria conta
        self.criar_conta = ctk.CTkButton(card, text="Não tem conta? Criar conta", fg_color="transparent",
                                         text_color=("#1F6AA5", "#5FA8E8"), hover_color=("gray85", "gray25"),
                                         command=self._criar_conta)

        # Botao no canto inferior direito: troca entre o login do usuario e o do administrador
        self.canto = ctk.CTkButton(self, text="", height=34, fg_color="transparent", border_width=1,
                                   text_color=("gray20", "gray80"), hover_color=("gray85", "gray25"),
                                   command=self._alternar)
        self.canto.place(relx=0.98, rely=0.97, anchor="se")

        self.senha.bind("<Return>", lambda _e: self._entrar())
        self.email.bind("<Return>", lambda _e: self.senha.focus())
        self._aplicar_modo()
        self.after(100, self.email.focus)

    def _alternar(self):
        self.perfil = (Perfil.ADMINISTRADOR if self.perfil is Perfil.USUARIO_COMUM
                       else Perfil.USUARIO_COMUM)
        self.erro.configure(text="")
        self._limpar_senha(self.email)
        self._aplicar_modo()

    def _limpar_senha(self, proximo_foco):
        # So apaga se houver senha digitada: apagar o campo vazio (que mostra "Senha") faz o
        # CTkEntry perder o placeholder e o modo oculto (•).
        if self.senha.get():
            self.senha.delete(0, "end")
        proximo_foco.focus()

    def _aplicar_modo(self):
        m = MODOS[self.perfil]
        self.selo.configure(text=m["selo"], fg_color=m["cor"])
        self.subtitulo.configure(text=m["subtitulo"])
        self.botao.configure(text=m["botao"], fg_color=m["cor"], hover_color=m["hover"])
        self.canto.configure(text=m["canto"])
        if self.perfil is Perfil.USUARIO_COMUM:
            self.criar_conta.pack(pady=(0, 4), before=self.erro)
        else:
            self.criar_conta.pack_forget()

    def _criar_conta(self):
        dados = perguntar(self, "Criar conta", [("nome", "Nome", "", None), ("email", "E-mail", "", None),
                                                ("senha", "Senha", "", "senha"),
                                                ("confirmacao", "Confirmar senha", "", "senha")])
        if dados and executar(lambda: self._sistema.usuarios.registrar(
                dados["nome"], dados["email"], dados["senha"], dados["confirmacao"])):
            informar("Conta criada no plano Gratuito. Agora é só entrar.")
            self.email.delete(0, "end")
            self.email.insert(0, dados["email"])
            self.senha.focus()

    def _entrar(self):
        try:
            usuario = self._sistema.autenticacao.entrar(self.email.get(), self.senha.get(), self.perfil)
        except SistemaException as erro:
            self.erro.configure(text=str(erro))
            self._limpar_senha(self.senha)
            return
        self._ao_entrar(usuario)
