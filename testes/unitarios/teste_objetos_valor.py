import pytest

from identidade.dominio.erros import CpfInvalido, EmailInvalido, SenhaFraca
from identidade.dominio.objetos_valor import Cpf, Email, PoliticaSenha


class TesteCpf:
    @pytest.mark.parametrize("bruto", ["529.982.247-25", "52998224725", " 529982247-25 "])
    def teste_aceita_cpf_valido_com_ou_sem_mascara(self, bruto: str) -> None:
        assert Cpf(bruto).valor == "52998224725"

    @pytest.mark.parametrize("bruto", ["52998224724", "11111111111", "123", "", "abcdefghijk"])
    def teste_rejeita_cpf_invalido(self, bruto: str) -> None:
        with pytest.raises(CpfInvalido):
            Cpf(bruto)

    def teste_mascara_esconde_inicio_e_digitos_verificadores(self) -> None:
        assert Cpf("52998224725").mascarado() == "***.982.247-**"


class TesteEmail:
    def teste_normaliza_para_minusculas(self) -> None:
        assert Email("  Maria@Example.COM ").valor == "maria@example.com"

    @pytest.mark.parametrize("bruto", ["sem-arroba", "a@b", "a b@c.com", ""])
    def teste_rejeita_email_invalido(self, bruto: str) -> None:
        with pytest.raises(EmailInvalido):
            Email(bruto)


class TestePoliticaSenha:
    def teste_aceita_senha_com_letras_e_numeros(self) -> None:
        PoliticaSenha.validar("SenhaForte123")

    @pytest.mark.parametrize("bruta", ["curta1", "somenteletras", "1234567890", "a1" * 40])
    def teste_rejeita_senha_fraca_ou_longa_demais(self, bruta: str) -> None:
        with pytest.raises(SenhaFraca):
            PoliticaSenha.validar(bruta)
