"""Entidade Usuario do contexto de Identidade.

Um usuário pode ser um comprador (COMPRADOR) ou um funcionário da revenda
(ADMINISTRADOR). Compradores precisam de CPF, pois a compra de um veículo exige
identificação. Administradores são criados apenas internamente, na subida do
serviço, e nunca pela API pública.
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from identidade.dominio.erros import NomeInvalido
from identidade.dominio.objetos_valor import Cpf, Email, Papel


def _normalizar_nome(nome: str) -> str:
    normalizado = " ".join(nome.split())
    if not 3 <= len(normalizado) <= 120:
        raise NomeInvalido()
    return normalizado


@dataclass(slots=True)
class Usuario:
    id: UUID
    nome: str
    email: Email
    hash_senha: str
    papel: Papel
    criado_em: datetime
    cpf: Cpf | None = None
    telefone: str | None = None

    @classmethod
    def cadastrar_comprador(
        cls,
        *,
        nome: str,
        email: Email,
        cpf: Cpf,
        hash_senha: str,
        agora: datetime,
        telefone: str | None = None,
    ) -> "Usuario":
        return cls(
            id=uuid4(),
            nome=_normalizar_nome(nome),
            email=email,
            cpf=cpf,
            telefone=telefone.strip() if telefone else None,
            hash_senha=hash_senha,
            papel=Papel.COMPRADOR,
            criado_em=agora,
        )

    @classmethod
    def criar_administrador(
        cls, *, nome: str, email: Email, hash_senha: str, agora: datetime
    ) -> "Usuario":
        return cls(
            id=uuid4(),
            nome=_normalizar_nome(nome),
            email=email,
            hash_senha=hash_senha,
            papel=Papel.ADMINISTRADOR,
            criado_em=agora,
        )

    @property
    def e_administrador(self) -> bool:
        return self.papel is Papel.ADMINISTRADOR
