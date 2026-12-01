from uuid import uuid4

import pytest

from identidade.aplicacao.casos_de_uso.autenticar_usuario import AutenticarUsuario
from identidade.aplicacao.casos_de_uso.cadastrar_comprador import CadastrarComprador
from identidade.aplicacao.casos_de_uso.garantir_administrador import GarantirAdministrador
from identidade.aplicacao.casos_de_uso.obter_perfil import ObterPerfil
from identidade.aplicacao.dtos import CadastroCompradorEntrada
from identidade.dominio.erros import (
    CpfJaCadastrado,
    CredenciaisInvalidas,
    EmailJaCadastrado,
    NomeInvalido,
    UsuarioNaoEncontrado,
)
from identidade.dominio.objetos_valor import Papel
from testes.dubles import HashSenhaFalso, RelogioFixo, ServicoTokenFalso, UnidadeDeTrabalhoEmMemoria

ENTRADA_VALIDA = CadastroCompradorEntrada(
    nome="Maria  da   Silva",
    email="Maria@Example.com",
    cpf="529.982.247-25",
    senha="SenhaForte123",
    telefone="11999990000",
)


@pytest.fixture
def uow() -> UnidadeDeTrabalhoEmMemoria:
    return UnidadeDeTrabalhoEmMemoria()


@pytest.fixture
def hash_senha() -> HashSenhaFalso:
    return HashSenhaFalso()


def cadastrar(uow, hash_senha, dados: CadastroCompradorEntrada = ENTRADA_VALIDA):
    return CadastrarComprador(uow, hash_senha, RelogioFixo()).executar(dados)


class TesteCadastrarComprador:
    def teste_cadastra_comprador_com_dados_normalizados(self, uow, hash_senha) -> None:
        saida = cadastrar(uow, hash_senha)

        assert saida.nome == "Maria da Silva"
        assert saida.email == "maria@example.com"
        assert saida.papel == Papel.COMPRADOR.value
        assert saida.cpf_mascarado == "***.982.247-**"
        assert uow.confirmacoes == 1
        gravado = uow.usuarios.obter_por_id(saida.id)
        assert gravado is not None
        assert gravado.hash_senha == "hash::SenhaForte123"

    def teste_nao_permite_email_duplicado(self, uow, hash_senha) -> None:
        cadastrar(uow, hash_senha)
        with pytest.raises(EmailJaCadastrado):
            cadastrar(uow, hash_senha)

    def teste_nao_permite_cpf_duplicado(self, uow, hash_senha) -> None:
        cadastrar(uow, hash_senha)
        outro = CadastroCompradorEntrada(
            nome="Outra Pessoa",
            email="outra@example.com",
            cpf="52998224725",
            senha="SenhaForte123",
        )
        with pytest.raises(CpfJaCadastrado):
            cadastrar(uow, hash_senha, outro)

    def teste_rejeita_nome_curto(self, uow, hash_senha) -> None:
        dados = CadastroCompradorEntrada(
            nome="Al", email="al@example.com", cpf="52998224725", senha="SenhaForte123"
        )
        with pytest.raises(NomeInvalido):
            cadastrar(uow, hash_senha, dados)
        assert uow.confirmacoes == 0


class TesteAutenticarUsuario:
    def teste_emite_token_com_credenciais_corretas(self, uow, hash_senha) -> None:
        saida = cadastrar(uow, hash_senha)
        token = AutenticarUsuario(uow, hash_senha, ServicoTokenFalso()).executar(
            "maria@example.com", "SenhaForte123"
        )
        assert token.token_acesso == f"token-{saida.id}"

    def teste_rejeita_senha_errada(self, uow, hash_senha) -> None:
        cadastrar(uow, hash_senha)
        with pytest.raises(CredenciaisInvalidas):
            AutenticarUsuario(uow, hash_senha, ServicoTokenFalso()).executar(
                "maria@example.com", "SenhaErrada123"
            )

    def teste_email_inexistente_ainda_compara_senha_para_tempo_constante(
        self, uow, hash_senha
    ) -> None:
        caso_de_uso = AutenticarUsuario(uow, hash_senha, ServicoTokenFalso())
        with pytest.raises(CredenciaisInvalidas):
            caso_de_uso.executar("ninguem@example.com", "qualquer123")
        assert hash_senha.verificacoes == 1

    def teste_email_malformado_retorna_credenciais_invalidas(self, uow, hash_senha) -> None:
        with pytest.raises(CredenciaisInvalidas):
            AutenticarUsuario(uow, hash_senha, ServicoTokenFalso()).executar("invalido", "x")


class TesteObterPerfil:
    def teste_retorna_perfil(self, uow, hash_senha) -> None:
        saida = cadastrar(uow, hash_senha)
        assert ObterPerfil(uow).executar(saida.id).email == "maria@example.com"

    def teste_usuario_inexistente(self, uow) -> None:
        with pytest.raises(UsuarioNaoEncontrado):
            ObterPerfil(uow).executar(uuid4())


class TesteGarantirAdministrador:
    def teste_cria_administrador_uma_unica_vez(self, uow, hash_senha) -> None:
        caso_de_uso = GarantirAdministrador(uow, hash_senha, RelogioFixo())
        assert caso_de_uso.executar("Admin", "admin@revenda.com", "Admin12345") is True
        assert caso_de_uso.executar("Admin", "admin@revenda.com", "Admin12345") is False
        administradores = [u for u in uow.usuarios.itens.values() if u.papel is Papel.ADMINISTRADOR]
        assert len(administradores) == 1

    def teste_conflito_concorrente_e_ignorado(self, uow, hash_senha) -> None:
        uow.falhar_ao_confirmar = True
        criou = GarantirAdministrador(uow, hash_senha, RelogioFixo()).executar(
            "Admin", "admin@revenda.com", "Admin12345"
        )
        assert criou is False
