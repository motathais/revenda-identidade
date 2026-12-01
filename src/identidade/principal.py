"""Ponto de entrada do serviço de identidade.

Execução: uvicorn --factory identidade.principal:criar_app
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.orm import Session, sessionmaker

from identidade.adaptadores.http.contexto_requisicao import ContextoRequisicao
from identidade.adaptadores.http.erros import registrar_tratadores_erro
from identidade.adaptadores.http.rotas import roteador, roteador_saude
from identidade.adaptadores.persistencia.banco import criar_engine, criar_fabrica_sessoes
from identidade.infraestrutura.configuracao import Configuracao, obter_configuracao
from identidade.infraestrutura.conteiner import Conteiner
from identidade.infraestrutura.registro_log import configurar_log


def criar_app(
    configuracao: Configuracao | None = None,
    fabrica_sessoes: sessionmaker[Session] | None = None,
) -> FastAPI:
    configuracao = configuracao or obter_configuracao()
    configurar_log(configuracao.nivel_log)

    if fabrica_sessoes is None:
        fabrica_sessoes = criar_fabrica_sessoes(criar_engine(configuracao.url_banco))
    conteiner = Conteiner(configuracao, fabrica_sessoes)

    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
        if configuracao.admin_email and configuracao.admin_senha:
            conteiner.garantir_administrador().executar(
                configuracao.admin_nome,
                configuracao.admin_email,
                configuracao.admin_senha.get_secret_value(),
            )
        yield

    app = FastAPI(
        title="Revenda de Veículos | Serviço de Identidade",
        description=(
            "Cadastro e autenticação de compradores. Mantém os dados pessoais isolados "
            "do serviço de vendas e emite tokens JWT (RS256) validados via JWKS."
        ),
        version="1.0.0",
        docs_url="/identidade/docs",
        openapi_url="/identidade/openapi.json",
        redoc_url=None,
        lifespan=ciclo_de_vida,
    )
    app.state.conteiner = conteiner
    app.add_middleware(ContextoRequisicao)
    registrar_tratadores_erro(app)
    app.include_router(roteador)
    app.include_router(roteador_saude)
    return app
