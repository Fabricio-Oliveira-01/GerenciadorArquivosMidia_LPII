# Lançamento de excecoes de rros, permissoes e validacao.
from .excecoes_base import (
    SistemaException,
    ArquivoException,
    PastaException,
    UsuarioException,
    SegurancaException,
    PersistenciaException,
    DadoinvalidoException,
)

from .excecoes_arquivo import (
    ArquivoNaoEncontradoException,
    NomeDuplicadoException,
    EspacoInsuficienteException,
    ArquivoInvalidoException,
    ArquivoSomenteLeituraException,
    PrazoRestauracaoExpiradoException,
    ArquivoNaoEstaNaLixeiraException,
    LimiteVersoesExcedidoException,
    VersaoArquivoNaoEncontradaException,
)

from .excecoes_pasta import (
    PastaNaoEncontradaException,
    PastaCiclicaException,
)

from .excecoes_usuario import (
    UsuarioNaoEncontradoException,
    EmailJaCadastradoException,
)

from .excecoes_seguranca import (
    AcessoNegadoException,
    CredenciaisInvalidasException,
    UsuarioBloqueadoException,
    UsuarioSuspensoException,
    CompartilhamentoInvalidoException,
    LimiteCompartilhamentosException,
    CompartilhamentoExpiradoException,
)

from .excecoes_persistencia import (
    DadosPersistidosInvalidosException,
    FalhaPersistenciaException,
)
