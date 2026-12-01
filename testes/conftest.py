from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from identidade.adaptadores.persistencia.modelos import Base
from identidade.infraestrutura.configuracao import Configuracao
from identidade.principal import criar_app

ADMIN_EMAIL = "admin@revenda.com"
ADMIN_SENHA = "Admin12345"


@pytest.fixture
def cliente() -> Iterator[TestClient]:
    """Aplicação completa com banco SQLite em memória, criado do zero a cada teste."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    configuracao = Configuracao(
        ambiente="teste",
        rodadas_bcrypt=4,
        admin_email=ADMIN_EMAIL,
        admin_senha=SecretStr(ADMIN_SENHA),
    )
    app = criar_app(configuracao, sessionmaker(bind=engine, expire_on_commit=False))
    with TestClient(app) as cliente_teste:
        yield cliente_teste
    engine.dispose()
