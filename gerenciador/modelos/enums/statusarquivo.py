from enum import Enum

class StatusArquivo(Enum):
    EM_PROCESSAMENTO = 1
    ATIVO = 2
    ARQUIVADO = 3
    NA_LIXEIRA = 4
    EXCLUIDO = 5
    REJEITADO = 6