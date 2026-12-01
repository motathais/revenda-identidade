"""Objetos de entrada e saída dos casos de uso.

Separam o formato que a aplicação expõe do formato interno das entidades. A saída
nunca inclui o hash da senha e mostra o CPF apenas mascarado.
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from identidade.dominio.usuario import Usuario


@dataclass(frozen=True, slots=True)
class CadastroCompradorEntrada:
    nome: str
    email: str
    cpf: str
    senha: str
    telefone: str | None = None


@dataclass(frozen=True, slots=True)
class UsuarioSaida:
    id: UUID
    nome: str
    email: str
    papel: str
    criado_em: datetime
    cpf_mascarado: str | None
    telefone: str | None

    @classmethod
    def de_entidade(cls, usuario: Usuario) -> "UsuarioSaida":
        return cls(
            id=usuario.id,
            nome=usuario.nome,
            email=usuario.email.valor,
            papel=usuario.papel.value,
            criado_em=usuario.criado_em,
            cpf_mascarado=usuario.cpf.mascarado() if usuario.cpf else None,
            telefone=usuario.telefone,
        )
