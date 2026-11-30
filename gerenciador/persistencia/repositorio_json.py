# Guarda objetos em memoria (id -> objeto) e grava tudo num .json.
# Risco 04: grava em .tmp, fsync, troca com os.replace e mantem um .bak.
import json
import os
import shutil
from pathlib import Path

from gerenciador.excecoes import DadosPersistidosInvalidosException, FalhaPersistenciaException


class RepositorioJson:
    def __init__(self, caminho, criar_objeto):
        self._caminho = Path(caminho)
        self._bak = self._caminho.with_suffix(".json.bak")
        self._criar = criar_objeto
        self._itens = {}
        self._carregar()

    def _carregar(self) -> None:
        for candidato in (self._caminho, self._bak):
            if not candidato.exists():
                continue
            try:
                dados = json.loads(candidato.read_text(encoding="utf-8"))
                self._itens = {d["id"]: self._criar(d) for d in dados}
                return
            except (ValueError, KeyError):
                continue                    # arquivo truncado: tenta o .bak
        if self._caminho.exists():
            raise DadosPersistidosInvalidosException(f"{self._caminho.name} corrompido e sem backup válido.")

    def salvar(self) -> None:
        tmp = self._caminho.with_suffix(".json.tmp")
        try:
            self._caminho.parent.mkdir(parents=True, exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump([i.to_dict() for i in self._itens.values()], f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            if self._caminho.exists():
                shutil.copy2(self._caminho, self._bak)
            os.replace(tmp, self._caminho)
        except OSError as erro:
            raise FalhaPersistenciaException(f"Erro ao gravar {self._caminho.name}: {erro}") from erro

    def obter(self, id_):
        return self._itens.get(id_)

    def todos(self) -> list:
        return list(self._itens.values())

    def adicionar(self, item) -> None:
        self._itens[item.id] = item

    def remover(self, id_) -> None:
        self._itens.pop(id_, None)
