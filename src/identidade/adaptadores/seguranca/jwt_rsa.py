"""Emissão e validação de tokens JWT assinados com RS256.

O serviço de identidade assina os tokens com a chave privada e publica apenas a
chave pública no endpoint JWKS. O serviço de vendas busca essa chave pública e
valida os tokens sozinho, sem consultar o banco de identidade e sem conhecer
segredo nenhum. O token carrega somente o identificador do usuário e o papel,
nenhum dado pessoal.

Os nomes iss, aud, sub, iat, nbf, exp e jti são as claims padronizadas pela
RFC 7519 e por isso ficam como estão. A claim "papel" é própria desta solução.
"""

import base64
import hashlib
import json
from datetime import timedelta
from typing import Any
from uuid import UUID, uuid4

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey
from jwt.algorithms import RSAAlgorithm

from identidade.aplicacao.portas import DadosToken, Relogio, TokenEmitido
from identidade.dominio.erros import TokenInvalido
from identidade.dominio.objetos_valor import Papel
from identidade.dominio.usuario import Usuario

_ALGORITMO = "RS256"


def _impressao_digital_jwk(jwk: dict[str, Any]) -> str:
    """Identificador da chave (kid) calculado conforme a RFC 7638."""
    canonico = json.dumps(
        {"e": jwk["e"], "kty": jwk["kty"], "n": jwk["n"]}, separators=(",", ":"), sort_keys=True
    )
    resumo = hashlib.sha256(canonico.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(resumo).rstrip(b"=").decode("ascii")


class ServicoJwtRsa:
    def __init__(
        self,
        chave_privada_pem: bytes,
        *,
        emissor: str,
        audiencia: str,
        validade_segundos: int,
        relogio: Relogio,
    ) -> None:
        chave = serialization.load_pem_private_key(chave_privada_pem, password=None)
        if not isinstance(chave, RSAPrivateKey):
            raise ValueError("A chave de assinatura precisa ser RSA.")
        self._chave_privada = chave
        self._chave_publica = chave.public_key()
        self._emissor = emissor
        self._audiencia = audiencia
        self._validade = validade_segundos
        self._relogio = relogio

        jwk: dict[str, Any] = json.loads(RSAAlgorithm.to_jwk(self._chave_publica))
        self._kid = _impressao_digital_jwk(jwk)
        jwk.update({"kid": self._kid, "use": "sig", "alg": _ALGORITMO})
        self._jwks = {"keys": [jwk]}

    def emitir(self, usuario: Usuario) -> TokenEmitido:
        agora = self._relogio.agora()
        conteudo = {
            "iss": self._emissor,
            "aud": self._audiencia,
            "sub": str(usuario.id),
            "papel": usuario.papel.value,
            "iat": int(agora.timestamp()),
            "nbf": int(agora.timestamp()),
            "exp": int((agora + timedelta(seconds=self._validade)).timestamp()),
            "jti": uuid4().hex,
        }
        token = jwt.encode(
            conteudo, self._chave_privada, algorithm=_ALGORITMO, headers={"kid": self._kid}
        )
        return TokenEmitido(token_acesso=token, validade_segundos=self._validade)

    def verificar(self, token: str) -> DadosToken:
        try:
            claims = jwt.decode(
                token,
                self._chave_publica,
                algorithms=[_ALGORITMO],
                audience=self._audiencia,
                issuer=self._emissor,
                options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            )
            return DadosToken(sujeito=UUID(claims["sub"]), papel=Papel(claims["papel"]))
        except (jwt.PyJWTError, KeyError, ValueError) as erro:
            raise TokenInvalido() from erro

    def jwks(self) -> dict[str, list[dict[str, str]]]:
        return self._jwks
