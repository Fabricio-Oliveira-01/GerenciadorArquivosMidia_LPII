from .excecoes_base import ArquivoException, DadoinvalidoException

class ArquivoNaoEncontradoException(ArquivoException):
    def __init__(self, arquivo_id=None):
        self.arquivo_id = arquivo_id

        mensagem = "Arquivo nãoo encontrado."

        if arquivo_id is not None:
            mensagem = f"Arquivo com ID '{arquivo_id}' não encontrado."

        super().__init__(mensagem)


class NomeDuplicadoException(DadoinvalidoException):
    def __init__(self, nome):
        self.nome = nome

        super().__init__(
            f"Já existe um arquivo ou pasta com o nome '{nome}' neste local."
        )


class EspacoInsuficienteException(DadoinvalidoException):
    def __init__(self, espaco_disponivel=None, tamanho_arquivo=None):
        self.espaco_disponivel = espaco_disponivel
        self.tamanho_arquivo = tamanho_arquivo

        if espaco_disponivel is None or tamanho_arquivo is None:
            mensagem = "Espaço de armazenamento insuficiente."
        else:
            mensagem = (
                f"Espaço insuficiente: disponível {espaco_disponivel} bytes; "
                f"arquivo requer {tamanho_arquivo} bytes."
            )

        super().__init__(mensagem)


class ArquivoInvalidoException(DadoinvalidoException):
    pass


class ArquivoSomenteLeituraException(ArquivoException):
    def __init__(self, nome=None):
        mensagem = "Este arquivo não pode ser alterado no estado atual."

        if nome:
            mensagem = (
                f"O arquivo '{nome}' não pode ser alterado no estado atual."
            )

        super().__init__(mensagem)


class PrazoRestauracaoExpiradoException(ArquivoException):
    pass


class ArquivoNaoEstaNaLixeiraException(ArquivoException):
    pass
class LimiteVersoesExcedidoException(ArquivoException):
    def __init__(self, limite=None):
        self.limite = limite

        mensagem = "O limite de versões permitido foi atingido."

        if limite is not None:
            mensagem = f"O limite de {limite} versões foi atingido."

        super().__init__(mensagem)



class VersaoArquivoNaoEncontradaException(ArquivoException):
    pass
