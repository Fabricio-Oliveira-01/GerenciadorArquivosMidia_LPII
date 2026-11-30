
import json
import os
import tempfile

from pathlib import Path
from threading import RLock

from gerenciador.excecoes import (
    DadoInvalidoException,
    DadosPersistidosInvalidosException,
    FalhaPersistenciaException
)


class RepositorioJSON:

    def __init__(self, caminho):
        self.caminho = Path(caminho)
        self._trava = RLock()

        try:
            self.caminho.parent.mkdir(parents=True, exist_ok=True)

            if not self.caminho.exists():
                self.salvar_todos([])

        except OSError as erro:
            raise FalhaPersistenciaException(
                f"Não foi possível preparar o repositório: {erro}"
            ) from erro

    def carregar(self):

        with self._trava:
            try:
                with self.caminho.open("r", encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)

            except json.JSONDecodeError as erro:
                raise DadosPersistidosInvalidosException(
                    f"Arquivo JSON corrompido: {erro}"
                ) from erro

            except OSError as erro:
                raise FalhaPersistenciaException(
                    f"Erro ao ler o arquivo: {erro}"
                ) from erro

            if not isinstance(dados, list) or any(
                not isinstance(registro, dict) for registro in dados
            ):
                raise DadosPersistidosInvalidosException(
                    "O JSON precisa conter uma lista de dicionários."
                )

            return dados

    def salvar_todos(self, registros):

        if not isinstance(registros, list) or any(
            not isinstance(registro, dict) for registro in registros
        ):
            raise DadoInvalidoException(
                "Os registros precisam ser uma lista de dicionários."
            )

        with self._trava:
            temporario = None

            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self.caminho.parent,
                    suffix=".tmp",
                    delete=False
                ) as arquivo:

                    temporario = Path(arquivo.name)

                    json.dump(
                        registros,
                        arquivo,
                        ensure_ascii=False,
                        indent=4
                    )

                    arquivo.flush()
                    os.fsync(arquivo.fileno())

                os.replace(temporario, self.caminho)

            except (OSError, TypeError, ValueError) as erro:
                if temporario is not None:
                    try:
                        temporario.unlink(missing_ok=True)
                    except OSError:
                        pass

                raise FalhaPersistenciaException(
                    f"Erro ao salvar os dados: {erro}"
                ) from erro

    def adicionar(self, registro):

        if not isinstance(registro, dict) or registro.get("id") is None:
            raise DadoInvalidoException(
                "O registro precisa ser um dicionário com identificador."
            )

        with self._trava:
            registros = self.carregar()

            if any(r.get("id") == registro["id"] for r in registros):
                raise DadoInvalidoException(
                    "Já existe um registro com esse identificador."
                )

            registros.append(registro)
            self.salvar_todos(registros)

    def buscar_por_id(self, identificador):

        with self._trava:
            for registro in self.carregar():
                if registro.get("id") == identificador:
                    return registro

            return None

    def atualizar(self, identificador, novos_dados):

        if not isinstance(novos_dados, dict):
            raise DadoInvalidoException(
                "Os novos dados precisam ser um dicionário."
            )

        with self._trava:
            registros = self.carregar()

            for indice, registro in enumerate(registros):
                if registro.get("id") == identificador:
                    atualizado = dict(novos_dados)
                    atualizado["id"] = identificador

                    registros[indice] = atualizado
                    self.salvar_todos(registros)
                    return True

            return False

    def remover(self, identificador):

        with self._trava:
            registros = self.carregar()
            restantes = [
                r for r in registros if r.get("id") != identificador
            ]

            if len(restantes) == len(registros):
                return False

            self.salvar_todos(restantes)
            return True

    def existe(self, identificador):

        return self.buscar_por_id(identificador) is not None
