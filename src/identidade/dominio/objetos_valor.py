"""Objetos de valor do contexto de Identidade.

Objetos de valor são imutáveis e se validam no momento da criação. Assim, qualquer
instância de Email ou Cpf que circule pelo sistema já é garantidamente válida, e as
regras de formato ficam concentradas em um único lugar.
"""

import re
from dataclasses import dataclass
from enum import StrEnum

from identidade.dominio.erros import CpfInvalido, EmailInvalido, SenhaFraca

_PADRAO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_LIMITE_BYTES_BCRYPT = 72


class Papel(StrEnum):
    COMPRADOR = "COMPRADOR"
    ADMINISTRADOR = "ADMINISTRADOR"


@dataclass(frozen=True, slots=True)
class Email:
    valor: str

    def __post_init__(self) -> None:
        normalizado = self.valor.strip().lower()
        if len(normalizado) > 254 or not _PADRAO_EMAIL.match(normalizado):
            raise EmailInvalido()
        object.__setattr__(self, "valor", normalizado)

    def __str__(self) -> str:
        return self.valor


@dataclass(frozen=True, slots=True)
class Cpf:
    """CPF armazenado apenas com dígitos, validado pelos dígitos verificadores."""

    valor: str

    def __post_init__(self) -> None:
        digitos = re.sub(r"\D", "", self.valor)
        if not self._digitos_verificadores_validos(digitos):
            raise CpfInvalido()
        object.__setattr__(self, "valor", digitos)

    @staticmethod
    def _digitos_verificadores_validos(digitos: str) -> bool:
        if len(digitos) != 11 or digitos == digitos[0] * 11:
            return False
        for tamanho in (9, 10):
            soma = sum(int(digitos[i]) * (tamanho + 1 - i) for i in range(tamanho))
            esperado = (soma * 10) % 11 % 10
            if esperado != int(digitos[tamanho]):
                return False
        return True

    def mascarado(self) -> str:
        """Versão mascarada para exibição, evitando expor o documento completo."""
        return f"***.{self.valor[3:6]}.{self.valor[6:9]}-**"

    def __str__(self) -> str:
        return self.valor


class PoliticaSenha:
    """Regra mínima de senha: 8 a 72 bytes, com ao menos uma letra e um número.

    O limite de 72 bytes vem do bcrypt, que ignora o que passa disso.
    """

    TAMANHO_MINIMO = 8

    @classmethod
    def validar(cls, senha: str) -> None:
        if len(senha) < cls.TAMANHO_MINIMO:
            raise SenhaFraca("A senha deve ter pelo menos 8 caracteres.")
        if len(senha.encode("utf-8")) > _LIMITE_BYTES_BCRYPT:
            raise SenhaFraca("A senha deve ter no máximo 72 bytes.")
        if not re.search(r"[A-Za-z]", senha) or not re.search(r"\d", senha):
            raise SenhaFraca("A senha deve conter letras e números.")
