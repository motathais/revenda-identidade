from dataclasses import dataclass
from datetime import datetime
from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from identidade.dominio.objetos_valor import Cpf, Email, Papel
from identidade.dominio.usuario import Usuario


class RepositorioUsuarios(Protocol):
    def adicionar(self, usuario: Usuario) -> None: ...

    def obter_por_id(self, usuario_id: UUID) -> Usuario | None: ...

    def obter_por_email(self, email: Email) -> Usuario | None: ...

    def existe_cpf(self, cpf: Cpf) -> bool: ...


class UnidadeDeTrabalho(Protocol):
    """Delimita uma transação. Nada é gravado sem chamada explícita a confirmar()."""

    usuarios: RepositorioUsuarios

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        tipo_erro: type[BaseException] | None,
        erro: BaseException | None,
        rastreio: TracebackType | None,
    ) -> None: ...

    def confirmar(self) -> None: ...


class GeradorHashSenha(Protocol):
    def gerar(self, senha: str) -> str: ...

    def verificar(self, senha: str, hash_senha: str) -> bool: ...


@dataclass(frozen=True, slots=True)
class TokenEmitido:
    token_acesso: str
    validade_segundos: int
    tipo: str = "Bearer"


@dataclass(frozen=True, slots=True)
class DadosToken:
    sujeito: UUID
    papel: Papel


class ServicoToken(Protocol):
    def emitir(self, usuario: Usuario) -> TokenEmitido: ...

    def verificar(self, token: str) -> DadosToken: ...

    def jwks(self) -> dict[str, list[dict[str, str]]]: ...


class Relogio(Protocol):
    def agora(self) -> datetime: ...
