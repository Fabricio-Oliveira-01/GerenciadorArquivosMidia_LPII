from abc import ABC, abstractmethod

# Forma de ser reproduzido
class Reproduzivel(ABC):

    @property
    @abstractmethod
    def duracao_seg(self) -> int: ...

    @abstractmethod
    def reproduzir(self, usuario) -> None: ...


#end