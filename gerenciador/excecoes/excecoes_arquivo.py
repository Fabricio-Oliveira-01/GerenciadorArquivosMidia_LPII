
from .excecoes_base import ArquivoException, DadoInvalidoException

class ArquivoNaoEncontradoException(ArquivoException):
    """Arquivo solicitado não foi encontrado."""

class NomeDuplicadoException(DadoInvalidoException):
    """Já existe um item com esse nome na pastaa"""
class EspacoInsuficienteException(ArquivoException):
    def __init__(self, espaco_disponivel: int, tamanho_arquivo: int):
        self.espaco_disponivel = espaco_disponivel
        self.tamanho_arquivo = tamanho_arquivo

        super().__init__(
            f"Espaço insuficiente. Disponível: {espaco_disponivel} bytes. "
            f"Arquivo: {tamanho_arquivo} bytes."
        )


class ArquivoInvalidoException(DadoInvalidoException):
    """Arquivo não atende aos requisitos de validação"""


class ArquivoSomenteLeituraException(ArquivoException):
    def __init__(self, nome_arquivo: str | None = None):
        self.nome_arquivo = nome_arquivo

        mensagem = "Este arquivo está disponível somente para leitura."

        if nome_arquivo:
            mensagem = (
                f"O arquivo '{nome_arquivo}' está disponível somente para leitura"
            )

        super().__init__(mensagem)


class PrazoRestauracaoExpiradoException(ArquivoException):
    """Prazo permitido para restaurar o arquivo expirou."""


class ArquivoNaoEstaNaLixeiraException(ArquivoException):
    """Arquivo não está na lixeira."""


class LimiteVersoesExcedidoException(ArquivoException):
    """Limite de versões permitido pelo plano foi excedido."""


class VersaoArquivoNaoEncontradaException(ArquivoException):
    """Versão solicitada não foi encontrada."""
