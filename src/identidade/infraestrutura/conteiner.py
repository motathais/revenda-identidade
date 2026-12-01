"""Raiz de composição: o único lugar que conhece as implementações concretas.

O contêiner monta os casos de uso entregando a cada um as implementações das
portas (repositório SQLAlchemy, bcrypt, JWT). Cada chamada cria uma nova unidade
de trabalho, de modo que requisições diferentes nunca compartilham transação.
"""

from sqlalchemy.orm import Session, sessionmaker

from identidade.adaptadores.persistencia.unidade_de_trabalho import UnidadeDeTrabalhoSqlAlchemy
from identidade.adaptadores.seguranca.hash_bcrypt import HashSenhaBcrypt
from identidade.adaptadores.seguranca.jwt_rsa import ServicoJwtRsa
from identidade.aplicacao.casos_de_uso.autenticar_usuario import AutenticarUsuario
from identidade.aplicacao.casos_de_uso.cadastrar_comprador import CadastrarComprador
from identidade.aplicacao.casos_de_uso.garantir_administrador import GarantirAdministrador
from identidade.aplicacao.casos_de_uso.obter_perfil import ObterPerfil
from identidade.aplicacao.portas import Relogio
from identidade.infraestrutura.chaves import carregar_chave_privada_pem
from identidade.infraestrutura.configuracao import Configuracao
from identidade.infraestrutura.relogio import RelogioSistema


class Conteiner:
    def __init__(
        self,
        configuracao: Configuracao,
        fabrica_sessoes: sessionmaker[Session],
        relogio: Relogio | None = None,
    ) -> None:
        self.configuracao = configuracao
        self.fabrica_sessoes = fabrica_sessoes
        self.relogio = relogio or RelogioSistema()
        self.hash_senha = HashSenhaBcrypt(rodadas=configuracao.rodadas_bcrypt)
        self.servico_token = ServicoJwtRsa(
            carregar_chave_privada_pem(configuracao),
            emissor=configuracao.jwt_emissor,
            audiencia=configuracao.jwt_audiencia,
            validade_segundos=configuracao.jwt_validade_segundos,
            relogio=self.relogio,
        )
        self._autenticar = AutenticarUsuario(self._uow(), self.hash_senha, self.servico_token)

    def _uow(self) -> UnidadeDeTrabalhoSqlAlchemy:
        return UnidadeDeTrabalhoSqlAlchemy(self.fabrica_sessoes)

    def cadastrar_comprador(self) -> CadastrarComprador:
        return CadastrarComprador(self._uow(), self.hash_senha, self.relogio)

    def autenticar_usuario(self) -> AutenticarUsuario:
        # Reaproveita a instância para não recalcular o hash fictício a cada login.
        # A unidade de trabalho interna abre uma sessão nova a cada uso.
        return self._autenticar

    def obter_perfil(self) -> ObterPerfil:
        return ObterPerfil(self._uow())

    def garantir_administrador(self) -> GarantirAdministrador:
        return GarantirAdministrador(self._uow(), self.hash_senha, self.relogio)
