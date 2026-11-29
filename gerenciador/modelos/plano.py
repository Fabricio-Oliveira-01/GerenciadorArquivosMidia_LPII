from __future__ import annotations

from abc import ABC, abstractmethod

# Contrato dos planos. Os limites estao nas subclasses
class Plano(ABC):
    def __init__(self, nome: str):
        self._nome = nome

    @property
    def nome(self) -> str:
        return self._nome

    @property
    @abstractmethod
    def cota_maxima(self) -> int: ...

    @property
    @abstractmethod
    def tamanho_max_arquivo(self) -> int: ...

    @property
    @abstractmethod
    def limite_versoes(self) -> int: ...

    @property
    @abstractmethod
    def limite_compartilhamentos(self) -> int: ...

    @property
    @abstractmethod
    def duracao_max_video(self) -> int: ...

    @property
    @abstractmethod
    def resolucao_max_video(self) -> int: ...

    def cabe(self, uso_atual: int, novo_arquivo: int) -> bool:
        return uso_atual + novo_arquivo <= self.cota_maxima_bytes

    def to_dict(self) -> dict:
        return {"tipo": type(self).__name__, "nome": self._nome, ** self._dados_especificos()}

    def _dados_especificos(self) -> dict:
        return{}


#end