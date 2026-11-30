# Arquivo principal de execucao

import customtkinter as ctk

from gerenciador.modelos.administrador import Administrador
from gerenciador.servicos.sistema import Sistema
from gerenciador.menu.dialogos import ESPERA_MS
from gerenciador.menu.tela_admin import TelaAdmin
from gerenciador.menu.tela_login import TelaLogin
from gerenciador.menu.tela_usuario import TelaUsuario

# 

class Aplicacao(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Gerenciador de Arquivos e Mídia")
        self.geometry("1100x650")
        self.minsize(900, 520)
        self.sistema = Sistema()          # carrega dados/ e limpa a lixeira vencida (RN07)
        self.tela = None
        self.mostrar_login()

    def _trocar(self, tela):
        if self.tela is not None:          # esconde ja e apaga depois (ver ESPERA_MS)
            antiga = self.tela
            antiga.pack_forget()
            self.after(ESPERA_MS, antiga.destroy)
        self.tela = tela
        tela.pack(fill="both", expand=True)

    def mostrar_login(self):
        self._trocar(TelaLogin(self, self.sistema, ao_entrar=self._entrar))

    # Cada perfil so chega na sua propria tela
    def _entrar(self, usuario):
        tela = TelaAdmin if isinstance(usuario, Administrador) else TelaUsuario
        self._trocar(tela(self, self.sistema, usuario, ao_sair=self.mostrar_login))


if __name__ == "__main__":
    Aplicacao().mainloop()
