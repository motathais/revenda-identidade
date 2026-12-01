from identidade.aplicacao.dtos import CadastroCompradorEntrada, UsuarioSaida
from identidade.aplicacao.portas import GeradorHashSenha, Relogio, UnidadeDeTrabalho
from identidade.dominio.erros import CpfJaCadastrado, EmailJaCadastrado
from identidade.dominio.objetos_valor import Cpf, Email, PoliticaSenha
from identidade.dominio.usuario import Usuario


class CadastrarComprador:
    """Cadastra um comprador. O cadastro é pré-requisito para comprar um veículo."""

    def __init__(
        self, uow: UnidadeDeTrabalho, hash_senha: GeradorHashSenha, relogio: Relogio
    ) -> None:
        self._uow = uow
        self._hash_senha = hash_senha
        self._relogio = relogio

    def executar(self, dados: CadastroCompradorEntrada) -> UsuarioSaida:
        email = Email(dados.email)
        cpf = Cpf(dados.cpf)
        PoliticaSenha.validar(dados.senha)

        with self._uow as uow:
            if uow.usuarios.obter_por_email(email) is not None:
                raise EmailJaCadastrado()
            if uow.usuarios.existe_cpf(cpf):
                raise CpfJaCadastrado()

            usuario = Usuario.cadastrar_comprador(
                nome=dados.nome,
                email=email,
                cpf=cpf,
                telefone=dados.telefone,
                hash_senha=self._hash_senha.gerar(dados.senha),
                agora=self._relogio.agora(),
            )
            uow.usuarios.adicionar(usuario)
            uow.confirmar()

        return UsuarioSaida.de_entidade(usuario)
