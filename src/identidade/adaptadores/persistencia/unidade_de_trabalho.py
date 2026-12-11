from types import TracebackType
from typing import Self

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from identidade.adaptadores.persistencia.repositorios import RepositorioUsuariosSqlAlchemy
from identidade.dominio.erros import ErroConflito


class UnidadeDeTrabalhoSqlAlchemy:
    def __init__(self, fabrica_sessoes: sessionmaker[Session]) -> None:
        self._fabrica_sessoes = fabrica_sessoes

    def __enter__(self) -> Self:
        self._sessao = self._fabrica_sessoes()
        self.usuarios = RepositorioUsuariosSqlAlchemy(self._sessao)
        return self

    def __exit__(
        self,
        tipo_erro: type[BaseException] | None,
        erro: BaseException | None,
        rastreio: TracebackType | None,
    ) -> None:
        self._sessao.rollback()
        self._sessao.close()

    def confirmar(self) -> None:
        try:
            self._sessao.commit()
        except IntegrityError as erro:
            self._sessao.rollback()
            raise ErroConflito("Registro duplicado.") from erro
