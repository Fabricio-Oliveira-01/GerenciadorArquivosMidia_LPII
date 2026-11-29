from __future__ import annotations

import threading

from gerenciador.excecoes import (
    CotaExcedidaException,
    DadoInvalidoException,
    UsuarioSomenteLeituraException,
)
from gerenciador.modelos.enums import Perfil, StatusArquivo
from gerenciador.modelos.plano import Plano
from gerenciador.modelos.plano_fabrica import plano_from_dict
from gerenciador.modelos.plano_gratuito import PlanoGratuito
from gerenciador.modelos.usuario import Usuario

# Gravar o uso e ver se a cota foi atingida se tornam uma unica operacao
class UsuarioComum(Usuario):
    _TRAVA_COTA = threading.RLock()

    def __init__(self, nome: str, email: str, salt: str, senha: str, 
                 plano: Plano | None = None, *, id_: str | None = None):
        super().__init__(nome, email, salt, senha, id_ = id_)
        self._plano = plano or PlanoGratuito()
        self._espaco_usado = 0
        self._somente_leitura = False

    @property
    def plano(self) -> Plano:
        return self._plano

    @property
    def espaco_usado(self) -> int:
        return self._espaco_usado

    @property
    def somente_leitura(self) -> bool:
        return self._somente_leitura

    def cota_disponivel(self) -> bool:
        return self._somente_leitura

    def cota_disponivel(self) -> int:
        return max(0, self._plano.cota_maxima - self._espaco_usado)

    # Negativo libera espaco, positivo conta na cota
    def atualizar_espaco(self, delta_bytes: int) -> None:
        with self._TRAVA_COTA:
            if delta_bytes > 0:
                if self._somente_leitura:
                    raise UsuarioSomenteLeituraException()
                if not self._plano.cabe(self._espaco_usado, delta_bytes):
                    raise CotaExcedidaException(
                        f"Faltam {delta_bytes - self.cota_disponivel()} bytes na cota."
                    )
                self._espaco_usado = max(0, self.espaco_usado + delta_bytes)
                self._reavaliar_somente_leitura()

    # Dowgrade eh aceito mesmo com uso acima da nova cota, mas vira somente leitura
    def alterar_plano(self, novo_plano: Plano) -> None:
        if novo_plano is None:
            raise DadoinvalidoException("Informe o novo plano.")
        with self._TRAVA_COTA:
            self._plano = novo_plano
            self._reavaliar_somente_leitura()

    def _reavaliar_somente_leitura(self) -> None:
        self._somente_leitura = self.espaco_usado > self._plano.cota_maxima

    def get_perfil(self) -> Perfil:
        return Perfil.USUARIO_COMUM

    def pode_acessar(self,arquivo) -> bool:
        return arquivo.dono_id == self.id

    def pode_excluir_definitivamente(self,arquivo) -> bool:
        return arquivo.dono_id == self.id and arquivo.status is StatusArquivo.NA_LIXEIRA

    def resolucao_max_video(self) -> int:
        return self._plano.resolucao_max_video

    def _dados_especificos(self) -> dict:
        return {
            "espaco_usado": self._espaco_usado,
            "somente_leitura": self._somente_leitura,
            "plano": self._plano.to_dict()
        }

    def _carregar_especifico(self, dados: dict) -> None:
        self._espaco_usado = dados["espaco_usado"]
        self._somente_leitura = dados["somente_leitura"]
        self._plano = ~plano_from_dict(dados["plano"])

#end