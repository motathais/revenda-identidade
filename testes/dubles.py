"""Dublês de teste: implementações em memória das portas, usadas nos testes unitários."""

from datetime import UTC, datetime
from types import TracebackType
from typing import Self
from uuid import UUID

from identidade.aplicacao.portas import DadosToken, TokenEmitido
from identidade.dominio.erros import ErroConflito
from identidade.dominio.objetos_valor import Cpf, Email
from identidade.dominio.usuario import Usuario


class RepositorioUsuariosEmMemoria:
    def __init__(self) -> None:
        self.itens: dict[UUID, Usuario] = {}

    def adicionar(self, usuario: Usuario) -> None:
        self.itens[usuario.id] = usuario

    def obter_por_id(self, usuario_id: UUID) -> Usuario | None:
        return self.itens.get(usuario_id)

    def obter_por_email(self, email: Email) -> Usuario | None:
        return next((u for u in self.itens.values() if u.email == email), None)

    def existe_cpf(self, cpf: Cpf) -> bool:
        return any(u.cpf == cpf for u in self.itens.values())


class UnidadeDeTrabalhoEmMemoria:
    def __init__(self) -> None:
        self.usuarios = RepositorioUsuariosEmMemoria()
        self.confirmacoes = 0
        self.falhar_ao_confirmar = False

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        tipo_erro: type[BaseException] | None,
        erro: BaseException | None,
        rastreio: TracebackType | None,
    ) -> None:
        return None

    def confirmar(self) -> None:
        if self.falhar_ao_confirmar:
            raise ErroConflito("Registro duplicado.")
        self.confirmacoes += 1


class HashSenhaFalso:
    def __init__(self) -> None:
        self.verificacoes = 0

    def gerar(self, senha: str) -> str:
        return f"hash::{senha}"

    def verificar(self, senha: str, hash_senha: str) -> bool:
        self.verificacoes += 1
        return hash_senha == f"hash::{senha}"


class ServicoTokenFalso:
    def emitir(self, usuario: Usuario) -> TokenEmitido:
        return TokenEmitido(token_acesso=f"token-{usuario.id}", validade_segundos=60)

    def verificar(self, token: str) -> DadosToken:  # pragma: no cover
        raise NotImplementedError

    def jwks(self) -> dict[str, list[dict[str, str]]]:  # pragma: no cover
        return {"keys": []}


class RelogioFixo:
    def __init__(self, agora: datetime | None = None) -> None:
        self._agora = agora or datetime(2026, 1, 1, 12, 0, tzinfo=UTC)

    def agora(self) -> datetime:
        return self._agora
