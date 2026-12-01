"""Implementação do repositório de usuários com SQLAlchemy.

O repositório converte entre o modelo do banco (UsuarioModelo) e a entidade de
domínio (Usuario). Dessa forma o domínio não depende do ORM e o ORM não vaza para
os casos de uso.
"""

from datetime import UTC
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from identidade.adaptadores.persistencia.modelos import UsuarioModelo
from identidade.dominio.objetos_valor import Cpf, Email, Papel
from identidade.dominio.usuario import Usuario


def _para_entidade(modelo: UsuarioModelo) -> Usuario:
    criado_em = modelo.criado_em
    if criado_em.tzinfo is None:
        criado_em = criado_em.replace(tzinfo=UTC)
    return Usuario(
        id=modelo.id,
        nome=modelo.nome,
        email=Email(modelo.email),
        cpf=Cpf(modelo.cpf) if modelo.cpf else None,
        telefone=modelo.telefone,
        hash_senha=modelo.hash_senha,
        papel=Papel(modelo.papel),
        criado_em=criado_em,
    )


class RepositorioUsuariosSqlAlchemy:
    def __init__(self, sessao: Session) -> None:
        self._sessao = sessao

    def adicionar(self, usuario: Usuario) -> None:
        self._sessao.add(
            UsuarioModelo(
                id=usuario.id,
                nome=usuario.nome,
                email=usuario.email.valor,
                cpf=usuario.cpf.valor if usuario.cpf else None,
                telefone=usuario.telefone,
                hash_senha=usuario.hash_senha,
                papel=usuario.papel.value,
                criado_em=usuario.criado_em,
            )
        )

    def obter_por_id(self, usuario_id: UUID) -> Usuario | None:
        modelo = self._sessao.get(UsuarioModelo, usuario_id)
        return _para_entidade(modelo) if modelo else None

    def obter_por_email(self, email: Email) -> Usuario | None:
        modelo = self._sessao.scalar(
            select(UsuarioModelo).where(UsuarioModelo.email == email.valor)
        )
        return _para_entidade(modelo) if modelo else None

    def existe_cpf(self, cpf: Cpf) -> bool:
        consulta = select(UsuarioModelo.id).where(UsuarioModelo.cpf == cpf.valor).limit(1)
        return self._sessao.scalar(consulta) is not None
