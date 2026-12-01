from fastapi.testclient import TestClient

from testes.conftest import ADMIN_EMAIL, ADMIN_SENHA

COMPRADOR = {
    "nome": "Maria da Silva",
    "email": "maria@example.com",
    "cpf": "529.982.247-25",
    "senha": "SenhaForte123",
    "telefone": "11999990000",
}


def fazer_login(cliente: TestClient, email: str, senha: str) -> str:
    resposta = cliente.post("/identidade/login", json={"email": email, "senha": senha})
    assert resposta.status_code == 200, resposta.text
    return resposta.json()["access_token"]


def teste_fluxo_cadastro_login_e_perfil(cliente: TestClient) -> None:
    criado = cliente.post("/identidade/cadastro", json=COMPRADOR)
    assert criado.status_code == 201
    corpo = criado.json()
    assert corpo["papel"] == "COMPRADOR"
    assert corpo["cpf_mascarado"] == "***.982.247-**"
    assert "senha" not in corpo and "hash_senha" not in corpo

    token = fazer_login(cliente, "maria@example.com", "SenhaForte123")
    perfil = cliente.get("/identidade/perfil", headers={"Authorization": f"Bearer {token}"})
    assert perfil.status_code == 200
    assert perfil.json()["id"] == corpo["id"]


def teste_cadastro_duplicado_retorna_409(cliente: TestClient) -> None:
    cliente.post("/identidade/cadastro", json=COMPRADOR)
    resposta = cliente.post("/identidade/cadastro", json=COMPRADOR)
    assert resposta.status_code == 409
    assert resposta.json()["erro"]["codigo"] == "email_ja_cadastrado"


def teste_cpf_invalido_retorna_422(cliente: TestClient) -> None:
    resposta = cliente.post("/identidade/cadastro", json={**COMPRADOR, "cpf": "111.111.111-11"})
    assert resposta.status_code == 422
    assert resposta.json()["erro"]["codigo"] == "cpf_invalido"


def teste_corpo_invalido_retorna_422_padronizado(cliente: TestClient) -> None:
    resposta = cliente.post("/identidade/cadastro", json={"nome": "x"})
    assert resposta.status_code == 422
    erro = resposta.json()["erro"]
    assert erro["codigo"] == "erro_validacao"
    assert {d["campo"] for d in erro["detalhes"]} >= {"email", "senha"}


def teste_login_invalido_retorna_401(cliente: TestClient) -> None:
    resposta = cliente.post("/identidade/login", json={"email": "x@y.com", "senha": "errada123"})
    assert resposta.status_code == 401
    assert resposta.headers["WWW-Authenticate"] == "Bearer"


def teste_perfil_sem_token_ou_com_token_invalido(cliente: TestClient) -> None:
    assert cliente.get("/identidade/perfil").status_code == 401
    invalido = cliente.get("/identidade/perfil", headers={"Authorization": "Bearer abc"})
    assert invalido.status_code == 401
    assert invalido.json()["erro"]["codigo"] == "token_invalido"


def teste_administrador_inicial_criado_na_subida(cliente: TestClient) -> None:
    token = fazer_login(cliente, ADMIN_EMAIL, ADMIN_SENHA)
    perfil = cliente.get("/identidade/perfil", headers={"Authorization": f"Bearer {token}"})
    assert perfil.json()["papel"] == "ADMINISTRADOR"


def teste_jwks_publica_somente_chave_publica(cliente: TestClient) -> None:
    resposta = cliente.get("/identidade/.well-known/jwks.json")
    assert resposta.status_code == 200
    chave = resposta.json()["keys"][0]
    assert chave["kty"] == "RSA" and chave["alg"] == "RS256" and "kid" in chave
    assert "d" not in chave


def teste_saude(cliente: TestClient) -> None:
    assert cliente.get("/identidade/saude/vivo").json() == {"status": "ok"}
    pronto = cliente.get("/identidade/saude/pronto")
    assert pronto.status_code == 200
    assert pronto.json() == {"status": "ok", "banco": "ok"}
    assert pronto.headers["X-Request-ID"]
