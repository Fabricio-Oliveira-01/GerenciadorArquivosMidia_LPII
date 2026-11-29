from abc import ABC, abstractmethod

# Audio eh unico que fica de fora
class Compactavel(ABC):

    @abstractmethod
    def pode_compactar(self) -> bool: ...

    # Devolve e compacta quantos bytes foram eco
    @abstractmethod
    def compactar(self) -> int: ...


#end