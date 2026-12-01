"""Configuração lida de variáveis de ambiente (ou de um arquivo .env local).

O nome de cada variável é o nome do campo em maiúsculas. Por exemplo, o campo
url_banco é lido da variável URL_BANCO.
"""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracao(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ambiente: Literal["desenvolvimento", "teste", "producao"] = "desenvolvimento"
    nivel_log: str = "INFO"
    url_banco: str = "sqlite:///./identidade.db"

    chave_privada_jwt: SecretStr | None = None
    arquivo_chave_privada_jwt: str | None = None
    jwt_emissor: str = "revenda-identidade"
    jwt_audiencia: str = "revenda-api"
    jwt_validade_segundos: int = 3600

    rodadas_bcrypt: int = 12

    admin_nome: str = "Administrador"
    admin_email: str | None = None
    admin_senha: SecretStr | None = None


@lru_cache
def obter_configuracao() -> Configuracao:
    return Configuracao()
