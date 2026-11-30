from gerenciador.excecoes import AcessoNegadoException

def verificar_proprietario(usuario_id, proprietario_id):

    if usuario_id != proprietario_id:
        raise AcessoNegadoException(
            "Somente o proprietário pode realizar esta operação."
        )

    return True


def verificar_permissao(permissao, acao: str):

    if hasattr(permissao, "value"):
        permissao = permissao.value

    permissao = str(permissao).upper()
    acao = str(acao).upper()

    permissoes_validas = {
        "READ": {"READ"},
        "EDIT": {"READ", "EDIT"}
    }

    if permissao not in permissoes_validas:
        raise AcessoNegadoException("Permissão inválida.")

    if acao not in permissoes_validas[permissao]:
        raise AcessoNegadoException(
            "O usuário não possui permissão para esta operação."
        )

    return True


def verificar_arquivo_editavel(status):

    if hasattr(status, "value"):
        status = status.value

    status = str(status).upper()

    status_somente_leitura = {
        "ARCHIVED",
        "LOCKED",
        "ARQUIVADO",
        "BLOQUEADO"
    }

    if status in status_somente_leitura:
        raise AcessoNegadoException(
            "Este arquivo está disponível apenas para leitura."
        )

    return True