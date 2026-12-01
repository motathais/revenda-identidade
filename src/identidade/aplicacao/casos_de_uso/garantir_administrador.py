import logging

from identidade.aplicacao.portas import GeradorHashSenha, Relogio, UnidadeDeTrabalho
from identidade.dominio.erros import ErroConflito
from identidade.dominio.objetos_valor import Email, PoliticaSenha
from identidade.dominio.usuario import Usuario

registro = logging.getLogger(__name__)


class GarantirAdministrador:
    """Cria o usuário administrador inicial caso ele ainda não exista.

    É executado na subida do serviço. A operação é idempotente: se o administrador
    já existe, nada acontece. Se duas réplicas tentarem criar ao mesmo tempo, a
    restrição de unicidade do banco garante que apenas uma consiga.
    """

    def __init__(
        self, uow: UnidadeDeTrabalho, hash_senha: GeradorHashSenha, relogio: Relogio
    ) -> None:
        self._uow = uow
        self._hash_senha = hash_senha
        self._relogio = relogio

    def executar(self, nome: str, email: str, senha: str) -> bool:
        normalizado = Email(email)
        PoliticaSenha.validar(senha)
        with self._uow as uow:
            if uow.usuarios.obter_por_email(normalizado) is not None:
                return False
            administrador = Usuario.criar_administrador(
                nome=nome,
                email=normalizado,
                hash_senha=self._hash_senha.gerar(senha),
                agora=self._relogio.agora(),
            )
            uow.usuarios.adicionar(administrador)
            try:
                uow.confirmar()
            except ErroConflito:
                return False
        registro.info("Usuário administrador inicial criado: %s", normalizado)
        return True
