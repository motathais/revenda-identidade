import logging
import sys


def configurar_log(nivel: str) -> None:
    logging.basicConfig(
        level=nivel.upper(),
        stream=sys.stdout,
        format="%(asctime)s %(levelname)s [identidade] %(name)s: %(message)s",
        force=True,
    )
