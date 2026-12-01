import bcrypt


class HashSenhaBcrypt:
    """Hash de senha com bcrypt. O custo (rodadas) é configurável por ambiente."""

    def __init__(self, rodadas: int = 12) -> None:
        self._rodadas = rodadas

    def gerar(self, senha: str) -> str:
        sal = bcrypt.gensalt(rounds=self._rodadas)
        return bcrypt.hashpw(senha.encode("utf-8"), sal).decode("utf-8")

    def verificar(self, senha: str, hash_senha: str) -> bool:
        try:
            return bcrypt.checkpw(senha.encode("utf-8"), hash_senha.encode("utf-8"))
        except ValueError:
            return False
