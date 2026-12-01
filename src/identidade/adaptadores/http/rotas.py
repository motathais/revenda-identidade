from dataclasses import asdict

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from identidade.adaptadores.http.dependencias import ConteinerDep, DadosTokenAtual
from identidade.adaptadores.http.esquemas import (
    CadastroRequisicao,
    LoginRequisicao,
    TokenResposta,
    UsuarioResposta,
)
from identidade.adaptadores.persistencia.banco import banco_disponivel
from identidade.aplicacao.dtos import CadastroCompradorEntrada

roteador = APIRouter(prefix="/identidade", tags=["Identidade"])
roteador_saude = APIRouter(prefix="/identidade/saude", tags=["Saúde"])


@roteador.post(
    "/cadastro",
    status_code=status.HTTP_201_CREATED,
    response_model=UsuarioResposta,
    summary="Cadastra um comprador",
)
def cadastrar(corpo: CadastroRequisicao, conteiner: ConteinerDep) -> UsuarioResposta:
    saida = conteiner.cadastrar_comprador().executar(
        CadastroCompradorEntrada(
            nome=corpo.nome,
            email=str(corpo.email),
            cpf=corpo.cpf,
            senha=corpo.senha,
            telefone=corpo.telefone,
        )
    )
    return UsuarioResposta(**asdict(saida))


@roteador.post("/login", response_model=TokenResposta, summary="Autentica e emite token JWT")
def login(corpo: LoginRequisicao, conteiner: ConteinerDep) -> TokenResposta:
    token = conteiner.autenticar_usuario().executar(corpo.email, corpo.senha)
    return TokenResposta(
        access_token=token.token_acesso,
        token_type=token.tipo,
        expires_in=token.validade_segundos,
    )


@roteador.get("/perfil", response_model=UsuarioResposta, summary="Dados do usuário autenticado")
def perfil(dados_token: DadosTokenAtual, conteiner: ConteinerDep) -> UsuarioResposta:
    saida = conteiner.obter_perfil().executar(dados_token.sujeito)
    return UsuarioResposta(**asdict(saida))


@roteador.get(
    "/.well-known/jwks.json",
    summary="Chaves públicas para validação dos tokens (JWKS)",
)
def jwks(conteiner: ConteinerDep) -> JSONResponse:
    return JSONResponse(
        conteiner.servico_token.jwks(), headers={"Cache-Control": "public, max-age=300"}
    )


@roteador_saude.get("/vivo", summary="Processo está de pé")
def vivo() -> dict[str, str]:
    return {"status": "ok"}


@roteador_saude.get("/pronto", summary="Serviço pronto para receber tráfego")
def pronto(conteiner: ConteinerDep) -> JSONResponse:
    if banco_disponivel(conteiner.fabrica_sessoes):
        return JSONResponse({"status": "ok", "banco": "ok"})
    return JSONResponse({"status": "degradado", "banco": "indisponivel"}, status_code=503)
