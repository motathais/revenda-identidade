from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from identidade.aplicacao.portas import DadosToken
from identidade.dominio.erros import TokenInvalido
from identidade.infraestrutura.conteiner import Conteiner

_bearer = HTTPBearer(auto_error=False, description="Token obtido em POST /identidade/login")


def obter_conteiner(requisicao: Request) -> Conteiner:
    conteiner: Conteiner = requisicao.app.state.conteiner
    return conteiner


ConteinerDep = Annotated[Conteiner, Depends(obter_conteiner)]


def obter_dados_token(
    conteiner: ConteinerDep,
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> DadosToken:
    if credenciais is None or credenciais.scheme.lower() != "bearer":
        raise TokenInvalido()
    return conteiner.servico_token.verificar(credenciais.credentials)


DadosTokenAtual = Annotated[DadosToken, Depends(obter_dados_token)]
