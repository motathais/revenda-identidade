"""Carregamento da chave privada usada para assinar os tokens.

Em produção a chave é obrigatória e vem de um Secret (variável de ambiente ou
arquivo montado). Em desenvolvimento e testes, se nada for informado, uma chave
temporária é gerada na memória para não travar quem só quer rodar o projeto.
"""

import logging
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from identidade.infraestrutura.configuracao import Configuracao

registro = logging.getLogger(__name__)


def gerar_chave_privada_pem() -> bytes:
    chave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return chave.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )


def carregar_chave_privada_pem(configuracao: Configuracao) -> bytes:
    chave_informada = (
        configuracao.chave_privada_jwt.get_secret_value().strip()
        if configuracao.chave_privada_jwt
        else ""
    )
    if chave_informada:
        return chave_informada.replace("\\n", "\n").encode("utf-8")
    if configuracao.arquivo_chave_privada_jwt:
        return Path(configuracao.arquivo_chave_privada_jwt).read_bytes()
    if configuracao.ambiente in ("desenvolvimento", "teste"):
        registro.warning(
            "CHAVE_PRIVADA_JWT não informada. Gerando chave temporária "
            "(apenas para desenvolvimento e teste)."
        )
        return gerar_chave_privada_pem()
    raise RuntimeError("CHAVE_PRIVADA_JWT ou ARQUIVO_CHAVE_PRIVADA_JWT é obrigatória em produção.")
