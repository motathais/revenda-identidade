from uuid import UUID

from identidade.aplicacao.dtos import UsuarioSaida
from identidade.aplicacao.portas import UnidadeDeTrabalho
from identidade.dominio.erros import UsuarioNaoEncontrado


class ObterPerfil:
    def __init__(self, uow: UnidadeDeTrabalho) -> None:
        self._uow = uow

    def executar(self, usuario_id: UUID) -> UsuarioSaida:
        with self._uow as uow:
            usuario = uow.usuarios.obter_por_id(usuario_id)
        if usuario is None:
            raise UsuarioNaoEncontrado()
        return UsuarioSaida.de_entidade(usuario)
