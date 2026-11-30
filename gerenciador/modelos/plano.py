from __future__ import annotations

from gerenciador.excecoes import DadoInvalidoException
from gerenciador.modelos.constantes import GB, MB
from gerenciador.utils.formatacao import formatar_bytes


# Os planos so mudam nos limites, entao sao dois objetos desta classe (GRATUITO e PREMIUM, no fim do arquivo)
class Plano:
    def __init__(self, nome: str, cota_maxima: int, tamanho_max_arquivo: int, limite_versoes: int,
                 limite_compartilhamentos: int, duracao_max_video: int):
        self._nome = nome
        self._cota_maxima = cota_maxima
        self._tamanho_max_arquivo = tamanho_max_arquivo            # RN03
        self._limite_versoes = limite_versoes                      # RN09
        self._limite_compartilhamentos = limite_compartilhamentos  # RN12
        self._duracao_max_video = duracao_max_video                # RN02 (segundos)

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def cota_maxima(self) -> int:
        return self._cota_maxima

    @property
    def tamanho_max_arquivo(self) -> int:
        return self._tamanho_max_arquivo

    @property
    def limite_versoes(self) -> int:
        return self._limite_versoes

    @property
    def limite_compartilhamentos(self) -> int:
        return self._limite_compartilhamentos

    @property
    def duracao_max_video(self) -> int:
        return self._duracao_max_video

    # Texto da tela de planos
    def beneficios(self) -> list[str]:
        return [
            f"{formatar_bytes(self._cota_maxima)} de armazenamento",
            f"Arquivos de até {formatar_bytes(self._tamanho_max_arquivo)}",
            f"Vídeos de até {self._duracao_max_video // 60} minutos",
            f"Até {self._limite_versoes} versões de backup por arquivo",
            f"Até {self._limite_compartilhamentos} compartilhamentos ativos",
        ]

    def cabe(self, uso_atual: int, novo_arquivo: int) -> bool:
        return uso_atual + novo_arquivo <= self._cota_maxima

    def to_dict(self) -> dict:
        return {"nome": self._nome}

    @staticmethod
    def por_nome(nome: str) -> Plano:
        if nome not in PLANOS:
            raise DadoInvalidoException(f"Plano desconhecido: {nome}.")
        return PLANOS[nome]


# A cota total nao esta no README: 10 GB e 200 GB foram escolhidos pelo grupo
GRATUITO = Plano("Gratuito", 10 * GB, 200 * MB, 3, 8, 30 * 60)
PREMIUM = Plano("Premium", 200 * GB, 1 * GB, 20, 30, 240 * 60)
PLANOS = {GRATUITO.nome: GRATUITO, PREMIUM.nome: PREMIUM}
