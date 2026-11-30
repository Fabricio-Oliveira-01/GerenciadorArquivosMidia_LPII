from __future__ import annotations

import uuid
from typing import Callable, Iterable
from gerenciador.excecoes import(
    AcessoNegadoException,
    NomeDuplicadoException,
    PastaCiclicaException,
    PastaNaoVaziaException,
    ProfundidadeExcedidaException,
)
from gerenciador.modelos.constantes import MAX_PROFUNDIDADE_PASTAS
from gerenciador.seguranca.validadores import validar_texto_obrigatorio

BuscarPasta = Callable[[str], "Pasta | None"]
ListarFilhas = Callable[[str], "list[Pasta]"]

# Guarda apenas os ids
class Pasta:
    def __init__(self, nome: str, dono_id: str, pasta_pai_id: str | None = None, *,
                 id_: str | None = None):
        if not dono_id:
            raise AcessoNegadoException("Pasta precisa de um dono.")
        self._id = id_ or str(uuid.uuid4())
        self._nome = validar_texto_obrigatorio(nome, "nome")
        self._dono_id = dono_id
        self._pasta_pai_id = pasta_pai_id

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def dono_id(self) -> str:
        return self._dono_id

    @property
    def pasta_pai_id(self) -> str | None:
        return self._pasta_pai_id

    # Nome padrao, sem diferencias maisculas e minusculas
    @staticmethod
    def existe_nome_na_pasta(nome: str, nomes_existentes: Iterable[str]) -> bool:
        alvo = (nome or "").strip().casefold()
        return any(n.casefold() == alvo for n in nomes_existentes)

    @staticmethod
    def garantir_nome_livre(nome: str, nomes_existentes: Iterable[str]) -> None:
        if Pasta.existe_nome_na_pasta(nome, nomes_existentes):
            raise NomeDuplicadoException(f"Já existe um item chamado '{nome}' nesta pasta.")

    def renomear(self, novo_nome: str, nomes_existentes: Iterable[str]) -> None:
        novo_nome = validar_texto_obrigatorio(novo_nome, "nome")
        if novo_nome.casefold() != self._nome.casefold():
            self.garantir_nome_livre(novo_nome, nomes_existentes)
        self._nome = novo_nome

    # 1 para pasta na raiz, 2 para subpasta dela, e assim vai
    def calcular_profundidade(self, buscar_pasta: BuscarPasta) -> int:
        profundidade, atual, visitadas = 1, self, {self._id}
        while atual._pasta_pai_id:
            atual = buscar_pasta(atual._pasta_pai_id)
            if atual is None:
                break
            if atual._id in visitadas:
                raise PastaCiclicaException("Ciclo detectado na árvore de Pastas.")
            visitadas.add(atual._id)
            profundidade += 1
        return profundidade

    # 0 caso nao tenha nenhuma. Senao, 1+ a altura da maior
    def altura_subarvore(self, listar_filhas: ListarFilhas) -> int:
        return self._altura(listar_filhas, {self._id})

    def _altura(self, listar_filhas: ListarFilhas, visitadas: set[str]) -> int:
        alturas = []
        for filha in listar_filhas(self._id):
            if filha._id in visitadas:
                raise PastaCiclicaException("Ciclo detectado na árvore de Pastas.")
            alturas.append(1 + filha._altura(listar_filhas, visitadas | {filha._id}))
        return max(alturas, default = 0)

    def eh_ancestral_de(self, outra: "Pasta", buscar_pasta: BuscarPasta) -> bool:
        atual, visitadas = outra, set()
        while atual is not None and atual._id not in visitadas:
            if atual._id == self._id:
                return True
            visitadas.add(atual._id)
            atual = buscar_pasta(atual._pasta_pai_id) if atual._pasta_pai_id else None
        return False

    def criar_subpasta(self, nome: str, nomes_existentes: Iterable[str], buscar_pasta: BuscarPasta) -> "Pasta":
        self.garantir_nome_livre(nome, nomes_existentes)
        if self.calcular_profundidade(buscar_pasta) + 1 > MAX_PROFUNDIDADE_PASTAS:
            raise ProfundidadeExcedidaException()
        return Pasta(nome, self._dono_id, self._id)

    def mover_para(self, destino: "Pasta | None", nomes_existentes_destino: Iterable[str],
                   buscar_pasta: BuscarPasta, listar_filhas: ListarFilhas) -> None:
        if destino is not None:
            if destino._dono_id != self._dono_id:
                raise AcessoNegadoException("Não é possível mover para a pasta de outro usuário")
            if self.eh_ancestral_de(destino, buscar_pasta):
                raise PastaCiclicaException()
        # (estas linhas estavam dentro do if: mover para a raiz nao fazia nada)
        self.garantir_nome_livre(self._nome, nomes_existentes_destino)
        base = destino.calcular_profundidade(buscar_pasta) if destino else 0
        if base + 1 + self.altura_subarvore(listar_filhas) > MAX_PROFUNDIDADE_PASTAS:
            raise ProfundidadeExcedidaException()
        self._pasta_pai_id = destino._id if destino else None

    def adicionar_arquivo(self, arquivo, nomes_existentes: Iterable[str]) -> None:
        if arquivo.dono_id != self._dono_id:
            raise AcessoNegadoException("O arquivo pertence a outro usuário.")
        self.garantir_nome_livre(arquivo.nome, nomes_existentes)
        arquivo.mover_para_pasta(self._id)

    @staticmethod
    def validar_remocao(total_itens: int, cascata: bool) -> None:
        if total_itens > 0 and not cascata:
            raise PastaNaoVaziaException()

    def to_dict(self) -> dict:
        return{"id": self._id, "nome": self._nome, "dono_id": self._dono_id, "pasta_pai_id": self._pasta_pai_id}

    @classmethod
    def from_dict(cls, dados: dict) -> "Pasta":
        return cls(dados["nome"], dados["dono_id"], dados["pasta_pai_id"], id_ = dados["id"])


#end