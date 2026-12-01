from datetime import UTC, datetime, timedelta

import jwt
import pytest

from identidade.adaptadores.seguranca.hash_bcrypt import HashSenhaBcrypt
from identidade.adaptadores.seguranca.jwt_rsa import ServicoJwtRsa
from identidade.dominio.erros import TokenInvalido
from identidade.dominio.objetos_valor import Cpf, Email, Papel
from identidade.dominio.usuario import Usuario
from identidade.infraestrutura.chaves import gerar_chave_privada_pem
from testes.dubles import RelogioFixo

PEM = gerar_chave_privada_pem()


def criar_servico(relogio: RelogioFixo | None = None, validade: int = 60) -> ServicoJwtRsa:
    return ServicoJwtRsa(
        PEM,
        emissor="emissor",
        audiencia="audiencia",
        validade_segundos=validade,
        relogio=relogio or RelogioFixo(datetime.now(UTC)),
    )


def criar_usuario() -> Usuario:
    return Usuario.cadastrar_comprador(
        nome="Maria da Silva",
        email=Email("maria@example.com"),
        cpf=Cpf("52998224725"),
        hash_senha="x",
        agora=datetime.now(UTC),
    )


def teste_token_contem_apenas_identificador_e_papel() -> None:
    servico = criar_servico()
    usuario = criar_usuario()
    token = servico.emitir(usuario).token_acesso
    conteudo = jwt.decode(token, options={"verify_signature": False})
    assert conteudo["sub"] == str(usuario.id)
    assert conteudo["papel"] == "COMPRADOR"
    assert "email" not in conteudo
    assert "cpf" not in conteudo
    assert "nome" not in conteudo


def teste_verifica_token_emitido_e_kid_bate_com_jwks() -> None:
    servico = criar_servico()
    usuario = criar_usuario()
    token = servico.emitir(usuario).token_acesso
    dados = servico.verificar(token)
    assert dados.sujeito == usuario.id
    assert dados.papel is Papel.COMPRADOR
    cabecalho = jwt.get_unverified_header(token)
    assert cabecalho["kid"] == servico.jwks()["keys"][0]["kid"]
    assert "d" not in servico.jwks()["keys"][0]  # nenhuma parte privada exposta


def teste_rejeita_token_expirado() -> None:
    passado = RelogioFixo(datetime.now(UTC) - timedelta(hours=2))
    token = criar_servico(relogio=passado, validade=60).emitir(criar_usuario()).token_acesso
    with pytest.raises(TokenInvalido):
        criar_servico().verificar(token)


def teste_rejeita_token_assinado_por_outra_chave() -> None:
    outro = ServicoJwtRsa(
        gerar_chave_privada_pem(),
        emissor="emissor",
        audiencia="audiencia",
        validade_segundos=60,
        relogio=RelogioFixo(datetime.now(UTC)),
    )
    token = outro.emitir(criar_usuario()).token_acesso
    with pytest.raises(TokenInvalido):
        criar_servico().verificar(token)


def teste_rejeita_texto_que_nao_e_token() -> None:
    with pytest.raises(TokenInvalido):
        criar_servico().verificar("nao.e.um.token")


def teste_bcrypt_gera_e_verifica_hash() -> None:
    hash_senha = HashSenhaBcrypt(rodadas=4)
    gerado = hash_senha.gerar("SenhaForte123")
    assert gerado != "SenhaForte123"
    assert hash_senha.verificar("SenhaForte123", gerado)
    assert not hash_senha.verificar("Outra123", gerado)
    assert not hash_senha.verificar("SenhaForte123", "hash-invalido")
