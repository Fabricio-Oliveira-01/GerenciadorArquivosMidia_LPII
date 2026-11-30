
import re
import shutil
from pathlib import Path
from gerenciador.excecoes import (
    DadoInvalidoException,
    FalhaPersistenciaException,
    ArquivoNaoEncontradoException
)

class ArmazenamentoArquivos:

    def __init__(self, diretorio=None):
        raiz_projeto = Path(__file__).resolve().parents[2]

        if diretorio is None:
            self.diretorio = raiz_projeto / "dados" / "armazenamento"
        else:
            self.diretorio = Path(diretorio)

        try:
            self.diretorio.mkdir(parents=True, exist_ok=True)

        except OSError as erro:
            raise FalhaPersistenciaException(
                f"Não foi possível criar o armazenamento: {erro}"
            ) from erro

    @staticmethod
    def _validar_identificador(valor, campo):

        if not isinstance(valor, str):
            valor = str(valor)

        if not re.fullmatch(r"[A-Za-z0-9_-]+", valor):
            raise DadoInvalidoException(
                f"{campo} inválido."
            )

        return valor

    def guardar(self, caminho_origem, proprietario_id, arquivo_id):

        origem = Path(caminho_origem)

        proprietario_id = self._validar_identificador(
            proprietario_id,
            "Identificador do proprietário"
        )

        arquivo_id = self._validar_identificador(
            arquivo_id,
            "Identificador do arquivo"
        )

        if not origem.is_file():
            raise ArquivoNaoEncontradoException(
                "O arquivo de origem não foi encontrado."
            )

        pasta_usuario = self.diretorio / proprietario_id

        destino = pasta_usuario / (
            arquivo_id + origem.suffix.lower()
        )

        try:
            pasta_usuario.mkdir(parents=True, exist_ok=True)

            # Evita substituir acidentalmente um arquivo existente.
            if destino.exists():
                raise DadoInvalidoException(
                    "Já existe um arquivo armazenado com esse identificador."
                )

            shutil.copy2(origem, destino)

            return destino.relative_to(
                self.diretorio
            ).as_posix()

        except OSError as erro:
            raise FalhaPersistenciaException(
                f"Erro ao armazenar arquivo: {erro}"
            ) from erro

    def localizar(self, caminho_relativo):
        """
        Retorna o caminho absoluto de um arquivo armazenado.

        Impede que caminhos externos à pasta de armazenamento sejam acessados.
        """

        if not isinstance(caminho_relativo, str) or not caminho_relativo.strip():
            raise DadoInvalidoException(
                "Caminho relativo inválido."
            )

        caminho_normalizado = caminho_relativo.replace("\\", "/")
        caminho = Path(caminho_normalizado)

        if caminho.is_absolute() or ".." in caminho.parts:
            raise DadoInvalidoException(
                "Caminho de armazenamento inválido."
            )

        raiz = self.diretorio.resolve()

        destino = (raiz / caminho).resolve()

        if not destino.is_relative_to(raiz):
            raise DadoInvalidoException(
                "O caminho solicitado está fora do armazenamento."
            )

        return destino

    def existe(self, caminho_relativo):
        """Verifica se o conteúdo físico está armazenado."""

        caminho = self.localizar(caminho_relativo)

        return caminho.is_file()

    def tamanho(self, caminho_relativo):
        """Retorna o tamanho físico do arquivo em bytes."""

        caminho = self.localizar(caminho_relativo)

        if not caminho.is_file():
            raise ArquivoNaoEncontradoException(
                "Conteúdo do arquivo não encontrado."
            )

        return caminho.stat().st_size

    def remover(self, caminho_relativo):
        """Remove o conteúdo físico de um arquivo."""

        caminho = self.localizar(caminho_relativo)

        try:
            if not caminho.is_file():
                return False

            caminho.unlink()

            return True

        except OSError as erro:
            raise FalhaPersistenciaException(
                f"Não foi possível remover o arquivo: {erro}"
            ) from erro
