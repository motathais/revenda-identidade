"""Erros de domínio do contexto de Identidade.

Cada erro carrega um código estável (usado pela API para montar a resposta) e uma
mensagem legível. As classes base agrupam os erros por natureza, o que permite à
camada HTTP traduzir para o status correto sem conhecer cada erro individualmente.
"""


class ErroDominio(Exception):
    codigo = "erro_dominio"

    def __init__(self, mensagem: str) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem


class ErroValidacao(ErroDominio):
    codigo = "erro_validacao"


class EmailInvalido(ErroValidacao):
    codigo = "email_invalido"

    def __init__(self) -> None:
        super().__init__("E-mail inválido.")


class CpfInvalido(ErroValidacao):
    codigo = "cpf_invalido"

    def __init__(self) -> None:
        super().__init__("CPF inválido.")


class NomeInvalido(ErroValidacao):
    codigo = "nome_invalido"

    def __init__(self) -> None:
        super().__init__("Nome deve ter entre 3 e 120 caracteres.")


class SenhaFraca(ErroValidacao):
    codigo = "senha_fraca"


class ErroConflito(ErroDominio):
    codigo = "conflito"


class EmailJaCadastrado(ErroConflito):
    codigo = "email_ja_cadastrado"

    def __init__(self) -> None:
        super().__init__("Já existe um cadastro com este e-mail.")


class CpfJaCadastrado(ErroConflito):
    codigo = "cpf_ja_cadastrado"

    def __init__(self) -> None:
        super().__init__("Já existe um cadastro com este CPF.")


class ErroAutenticacao(ErroDominio):
    codigo = "nao_autenticado"


class CredenciaisInvalidas(ErroAutenticacao):
    codigo = "credenciais_invalidas"

    def __init__(self) -> None:
        super().__init__("E-mail ou senha inválidos.")


class TokenInvalido(ErroAutenticacao):
    codigo = "token_invalido"

    def __init__(self) -> None:
        super().__init__("Token de acesso inválido ou expirado.")


class ErroNaoEncontrado(ErroDominio):
    codigo = "nao_encontrado"


class UsuarioNaoEncontrado(ErroNaoEncontrado):
    codigo = "usuario_nao_encontrado"

    def __init__(self) -> None:
        super().__init__("Usuário não encontrado.")
