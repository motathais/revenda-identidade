from identidade.aplicacao.portas import (
    GeradorHashSenha,
    ServicoToken,
    TokenEmitido,
    UnidadeDeTrabalho,
)
from identidade.dominio.erros import CredenciaisInvalidas, EmailInvalido
from identidade.dominio.objetos_valor import Email


class AutenticarUsuario:
    """Valida e-mail e senha e emite um token de acesso assinado.

    Quando o e-mail não existe, a senha ainda é comparada com um hash fictício.
    Isso mantém o tempo de resposta parecido nos dois casos e impede que alguém
    descubra quais e-mails estão cadastrados medindo a demora da resposta.
    """

    def __init__(
        self, uow: UnidadeDeTrabalho, hash_senha: GeradorHashSenha, tokens: ServicoToken
    ) -> None:
        self._uow = uow
        self._hash_senha = hash_senha
        self._tokens = tokens
        self._hash_ficticio = hash_senha.gerar("senha-ficticia-para-tempo-constante-1")

    def executar(self, email: str, senha: str) -> TokenEmitido:
        try:
            normalizado = Email(email)
        except EmailInvalido as erro:
            raise CredenciaisInvalidas() from erro

        with self._uow as uow:
            usuario = uow.usuarios.obter_por_email(normalizado)

        if usuario is None:
            self._hash_senha.verificar(senha, self._hash_ficticio)
            raise CredenciaisInvalidas()
        if not self._hash_senha.verificar(senha, usuario.hash_senha):
            raise CredenciaisInvalidas()

        return self._tokens.emitir(usuario)
