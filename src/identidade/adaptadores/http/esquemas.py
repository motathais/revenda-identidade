"""Formato das requisições e respostas da API.

Os campos da resposta do login (access_token, token_type e expires_in) seguem os
nomes definidos pela especificação OAuth 2.0 (RFC 6749), que bibliotecas e
frontends já esperam. Por isso ficam em inglês.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CadastroRequisicao(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nome": "Maria da Silva",
                "email": "maria@example.com",
                "cpf": "529.982.247-25",
                "senha": "SenhaForte123",
                "telefone": "11999990000",
            }
        }
    )

    nome: str = Field(min_length=3, max_length=120)
    email: EmailStr
    cpf: str = Field(min_length=11, max_length=14, description="CPF, com ou sem máscara")
    senha: str = Field(min_length=8, max_length=72)
    telefone: str | None = Field(default=None, max_length=20)


class LoginRequisicao(BaseModel):
    email: str = Field(max_length=254)
    senha: str = Field(max_length=72)


class TokenResposta(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


class UsuarioResposta(BaseModel):
    id: UUID
    nome: str
    email: str
    papel: str
    cpf_mascarado: str | None
    telefone: str | None
    criado_em: datetime
