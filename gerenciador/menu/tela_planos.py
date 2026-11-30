# Tela de planos: limites de cada plano (vindos das RNs) e botao para trocar. Sem pagamento.
import customtkinter as ctk

from gerenciador.modelos.plano import PLANOS
from gerenciador.utils.formatacao import formatar_bytes
from gerenciador.menu.dialogos import confirmar, executar

CORES_PLANO = {"Gratuito": "#3B8ED0", "Premium": "#7B2CBF"}


class TelaPlanos(ctk.CTkFrame):
    def __init__(self, master, sistema, usuario, ao_alterar):
        super().__init__(master, fg_color="transparent")
        self.s = sistema
        self.usuario = usuario
        self._ao_alterar = ao_alterar
        self.desenhar()

    def desenhar(self):
        for w in self.winfo_children():
            w.destroy()
        u = self.usuario
        ctk.CTkLabel(self, text=f"Seu plano: {u.plano.nome}  •  usando {formatar_bytes(u.espaco_usado)} "
                                f"de {formatar_bytes(u.plano.cota_maxima)}",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", pady=(4, 2))
        ctk.CTkLabel(self, text="A troca é imediata e não envolve pagamento.",
                     text_color="gray60").pack(anchor="w", pady=(0, 12))

        grade = ctk.CTkFrame(self, fg_color="transparent")
        grade.pack(fill="both", expand=True)
        for coluna, plano in enumerate(PLANOS.values()):
            grade.grid_columnconfigure(coluna, weight=1, uniform="plano")
            self._cartao(grade, plano).grid(row=0, column=coluna, padx=10, sticky="nsew")

    def _cartao(self, master, plano):
        atual = plano.nome == self.usuario.plano.nome
        cor = CORES_PLANO.get(plano.nome, "#3B8ED0")
        cartao = ctk.CTkFrame(master, corner_radius=14, border_width=3 if atual else 1,
                              border_color=cor if atual else ("gray75", "gray30"))
        ctk.CTkFrame(cartao, height=8, corner_radius=4, fg_color=cor).pack(fill="x", padx=14, pady=(14, 10))
        ctk.CTkLabel(cartao, text=plano.nome, font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=18)
        if atual:
            ctk.CTkLabel(cartao, text="PLANO ATUAL", fg_color=cor, text_color="white", corner_radius=6,
                         padx=6, font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=18, pady=(4, 0))
        for item in plano.beneficios():
            ctk.CTkLabel(cartao, text=f"✓  {item}", anchor="w").pack(fill="x", padx=18, pady=3)
        ctk.CTkButton(cartao, text="Plano atual" if atual else f"Mudar para {plano.nome}", height=38,
                      fg_color="gray45" if atual else cor, state="disabled" if atual else "normal",
                      command=lambda: self._mudar(plano)).pack(fill="x", padx=18, pady=18)   # o redesenho vem adiado
        return cartao

    def _mudar(self, plano):
        aviso = ""
        if self.usuario.espaco_usado > plano.cota_maxima:
            aviso = (f"\n\nVocê usa {formatar_bytes(self.usuario.espaco_usado)}, mais que os "
                     f"{formatar_bytes(plano.cota_maxima)} do novo plano: a conta ficará somente leitura "
                     "até você liberar espaço.")
        if confirmar(f"Mudar para o plano {plano.nome}?{aviso}"):
            executar(lambda: self.s.usuarios.alterar_plano_proprio(self.usuario, plano.nome), self._ao_alterar)
