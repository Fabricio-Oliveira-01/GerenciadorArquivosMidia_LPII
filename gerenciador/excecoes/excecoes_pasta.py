
from .excecoes_base import PastaException

class PastaNaoEncontradaException(PastaException):
    def __init__(self, pasta_id=None):
        self.pasta_id = pasta_id

        mensagem = "Pasta não encontrada."
        if pasta_id is not None:
            mensagem = f"Pasta com ID '{pasta_id}' não encontrada."

        super().__init__(mensagem)


class PastaCiclicaException(PastaException):
    def __init__(self):
        super().__init__(
            "Não é possível mover uma pasta para dentro dela mesma "
            "ou de uma pasta descendente."
        )
