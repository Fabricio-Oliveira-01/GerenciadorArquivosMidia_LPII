# Pecas reaproveitadas pelas telas: formulario simples, mensagens e abrir arquivo.
import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from gerenciador.excecoes import SistemaException

# O CTkButton anima o clique 100 ms depois de soltar. Quando o clique apaga o proprio botao
# (redesenhar a lista, fechar janela, trocar de tela), esperamos um pouco mais para nao gerar
# erros "invalid command name" no terminal.
ESPERA_MS = 150


class Formulario(ctk.CTkToplevel):
    """campos: lista de (chave, rotulo, valor_padrao, opcoes)
    opcoes = lista -> menu de escolha | "senha" -> campo oculto | None -> texto livre"""

    def __init__(self, master, titulo, campos):
        super().__init__(master)
        self.title(titulo)
        self.resizable(False, False)
        self.resultado = None
        self._widgets = {}
        for chave, rotulo, padrao, opcoes in campos:
            ctk.CTkLabel(self, text=rotulo, anchor="w").pack(fill="x", padx=20, pady=(10, 0))
            if isinstance(opcoes, list):
                w = ctk.CTkOptionMenu(self, values=opcoes, width=300)
                w.set(padrao or opcoes[0])
            else:
                w = ctk.CTkEntry(self, width=300, show="•" if opcoes == "senha" else "")
                w.insert(0, str(padrao or ""))
            w.pack(padx=20)
            self._widgets[chave] = w
        botoes = ctk.CTkFrame(self, fg_color="transparent")
        botoes.pack(pady=16)
        ctk.CTkButton(botoes, text="OK", width=120, command=self._ok).pack(side="left", padx=6)
        ctk.CTkButton(botoes, text="Cancelar", width=120, fg_color="gray40",
                      command=lambda: self.after(ESPERA_MS, self.destroy)).pack(side="left", padx=6)
        self.bind("<Return>", lambda _e: self._ok())
        self.transient(master.winfo_toplevel())
        self.after(100, self._focar)

    def _focar(self):
        self.lift()
        self.focus_force()
        try:
            self.grab_set()
        except Exception:
            pass

    def _ok(self):
        self.resultado = {chave: w.get().strip() for chave, w in self._widgets.items()}
        self.after(ESPERA_MS, self.destroy)


def perguntar(master, titulo, campos) -> dict | None:
    janela = Formulario(master, titulo, campos)
    master.wait_window(janela)
    return janela.resultado


def janela(master, titulo, tamanho="620x420"):
    j = ctk.CTkToplevel(master)
    j.title(titulo)
    j.geometry(tamanho)
    j.transient(master.winfo_toplevel())
    j.after(100, j.lift)
    return j


# Roda uma acao do servico e mostra o erro da regra de negocio, se houver
def executar(acao, ao_concluir=None):
    try:
        resultado = acao()
    except SistemaException as erro:
        messagebox.showerror("Não foi possível", str(erro) or type(erro).__doc__)
        return None
    except OSError as erro:
        messagebox.showerror("Erro de arquivo", str(erro))
        return None
    if ao_concluir:
        ao_concluir()
    return resultado if resultado is not None else True


def confirmar(texto) -> bool:
    return messagebox.askyesno("Confirmar", texto)


def informar(texto) -> None:
    messagebox.showinfo("Pronto", texto)


def abrir_no_sistema(caminho) -> None:
    if sys.platform.startswith("win"):
        os.startfile(caminho)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(caminho)])


def linha(master):
    frame = ctk.CTkFrame(master, corner_radius=8)
    frame.pack(fill="x", pady=3, padx=2)
    return frame


def texto_vazio(master, texto):
    ctk.CTkLabel(master, text=texto, text_color="gray60").pack(pady=30)
