"""Serviços: regras de negócio e fronteira das transações.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""

from psycopg_pool import ConnectionPool

from clinica.servicos.tutor import TutorServico


class Servicos:
    """Ponto único de montagem, usado pela CLI e pela API."""

    def __init__(self, pool: ConnectionPool):
        self.tutores = TutorServico(pool)


__all__ = [
    "TutorServico",
    "Servicos",
]
