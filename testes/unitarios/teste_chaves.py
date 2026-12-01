from pathlib import Path

import pytest
from pydantic import SecretStr

from identidade.infraestrutura.chaves import carregar_chave_privada_pem, gerar_chave_privada_pem
from identidade.infraestrutura.configuracao import Configuracao

PEM = gerar_chave_privada_pem()


def teste_chave_informada_com_quebras_de_linha_escapadas() -> None:
    escapada = PEM.decode().replace("\n", "\\n")
    configuracao = Configuracao(ambiente="producao", chave_privada_jwt=SecretStr(escapada))
    assert carregar_chave_privada_pem(configuracao) == PEM


def teste_chave_em_arquivo(tmp_path: Path) -> None:
    arquivo = tmp_path / "jwt.pem"
    arquivo.write_bytes(PEM)
    configuracao = Configuracao(ambiente="producao", arquivo_chave_privada_jwt=str(arquivo))
    assert carregar_chave_privada_pem(configuracao) == PEM


def teste_chave_vazia_em_desenvolvimento_gera_temporaria() -> None:
    configuracao = Configuracao(ambiente="desenvolvimento", chave_privada_jwt=SecretStr("  "))
    assert carregar_chave_privada_pem(configuracao).startswith(b"-----BEGIN PRIVATE KEY-----")


def teste_producao_sem_chave_nao_sobe() -> None:
    with pytest.raises(RuntimeError):
        carregar_chave_privada_pem(Configuracao(ambiente="producao"))
