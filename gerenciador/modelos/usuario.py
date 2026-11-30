from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timedelta

# Importar 'annotations depois', assim como os modelos de seguranca
from gerenciador.excecoes import DadoInvalidoException, UsuarioBloqueadoException, UsuarioSuspensoException
from gerenciador.modelos.constantes import BLOQUEIO_LOGIN_MINUTOS, MAX_TENTATIVAS_LOGIN
from gerenciador.modelos.enums import Perfil
from gerenciador.seguranca.senha import verificar_senha
from gerenciador.seguranca.validadores import validar_email, validar_texto_obrigatorio
from gerenciador.utils.datas import datetime_para_texto, texto_para_datetime



class Usuario(ABC):
    def __init__(self, nome:str, email: str, salt: str, senha_hash: str, *,
        id_: str | None = None):
        self._id = id_ or str(uuid.uuid4())
        self._nome = validar_texto_obrigatorio(nome, "nome")
        self._email = validar_email(email)
        self._salt = salt
        self._senha_hash = senha_hash
        self._suspenso = False
        self._tentativas_falhas = 0
        self._bloqueado_ate: datetime | None = None
                 
    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def email(self) -> str:
        return self._email

    @property
    def salt(self) -> str:
        return self._salt

    @property
    def senha_hash(self) -> str:
        return self._senha_hash

    @property
    def suspenso(self) -> bool:
        return self._suspenso


    @suspenso.setter
    def suspenso(self, valor: bool) -> None:
        self._suspenso = bool(valor)

    @property
    def tentativas_falhas(self) -> int:
        return self._tentativas_falhas


    @tentativas_falhas.setter
    def tentativas_falhas(self, valor: int) -> None:
        if valor < 0:
            raise DadoInvalidoException("Não pode ser negativo o número de tentativas falhas.")
        self._tentativas_falhas = valor

    @property
    def bloqueado_ate(self) -> datetime | None:
        return self._bloqueado_ate

    @bloqueado_ate.setter
    def bloqueado_ate(self, valor: datetime | None) -> None:
        self._bloqueado_ate = valor

    # RN15 e Risco 01: 3 senhas erradas bloqueiam o login por 5 min
    def autenticar(self, senha: str, agora: datetime | None = None) -> bool:
        agora = agora or datetime.now()
        if self._suspenso:
            raise UsuarioSuspensoException("Usuário suspenso pelo administrador.")
        if self._bloqueado_ate and agora < self._bloqueado_ate:
            raise UsuarioBloqueadoException(self._bloqueado_ate.replace(microsecond=0))

        if verificar_senha(senha, self._salt, self._senha_hash):
            self._tentativas_falhas, self._bloqueado_ate = 0, None
            return True

        self._tentativas_falhas += 1
        if self._tentativas_falhas >= MAX_TENTATIVAS_LOGIN:
            self._tentativas_falhas = 0
            self._bloqueado_ate = agora + timedelta(minutes=BLOQUEIO_LOGIN_MINUTOS)
            raise UsuarioBloqueadoException(self._bloqueado_ate.replace(microsecond=0))
        return False

    def definir_credenciais(self, salt: str, senha_hash: str) -> None:
        self._salt, self._senha_hash = salt, senha_hash

    # Precisa validar os dois antes de alterar
    def alterar_dados(self, nome: str | None = None, email: str | None = None) -> None:
        novo_nome = validar_texto_obrigatorio(nome, "nome") if nome is not None else self.nome
        novo_email = validar_email(email) if email is not None else self._email
        self._nome, self._email = novo_nome, novo_email

    @abstractmethod
    def get_perfil(self) -> Perfil : ...

    @abstractmethod
    def pode_acessar(self, arquivo) -> bool: ...

    @abstractmethod
    def pode_excluir_definitivamente(self, arquivo) -> bool: ...

    def to_dict(self) -> dict:
        return {
            "perfil": self.get_perfil().name, "id": self._id, "nome": self._nome, "email": self._email,
            "salt": self._salt, "senha_hash": self._senha_hash,
            "suspenso": self._suspenso, "tentativas_falhas": self._tentativas_falhas,
            "bloqueado_ate": datetime_para_texto(self._bloqueado_ate),
            **self._dados_especificos(),
        }

    #Refaz sem precisar reavaliar as regras e sem passar pelo __init__
    @classmethod
    def from_dicts(cls, dados: dict) -> "Usuario":
        usuario = cls.__new__(cls)
        usuario._id = dados["id"]
        usuario._nome = dados["nome"]
        usuario._email = dados["email"]
        usuario._salt = dados["salt"]
        usuario._senha_hash = dados["senha_hash"]
        usuario._suspenso = dados["suspenso"]
        usuario._tentativas_falhas = dados["tentativas_falhas"]
        usuario._bloqueado_ate = texto_para_datetime(dados["bloqueado_ate"])
        usuario._carregar_especifico(dados)
        return usuario

    def _dados_especificos(self) -> dict:
        return {}

    def _carregar_especifico(self, dados: dict) -> None:
        pass

#end