# Lançamento de excecoes de rros, permissoes e validacao.

from .excecoes_base import (
    SistemaException,
    DadoInvalidoException,
    ArquivoException,
    PastaException,
    UsuarioException,
    SegurancaException,
    PersistenciaException,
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
    PastaNaoVaziaException,
    ProfundidadeExcedidaException,
)

from .excecoes_usuario import (
    UsuarioNaoEncontradoException,
    EmailJaCadastradoException,
    OperacaoAdministrativaInvalidaException,
    UsuarioSomenteLeituraException,
    CotaExcedidaException,
)

from .excecoes_seguranca import (
    AcessoNegadoException,
    CredenciaisInvalidasException,
    UsuarioBloqueadoException,
    UsuarioSuspensoException,
)

from .excecoes_compartilhamento import (
    CompartilhamentoInvalidoException,
    LimiteCompartilhamentoException,
    CompartilhamentoExpiradoException,
    TransicaoInvalidaException,
)

from .excecoes_persistencia import (
    DadosPersistidosInvalidosException,
    FalhaPersistenciaException,
)

