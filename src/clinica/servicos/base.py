"""Controle das transacoes dos servicos.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""

from collections.abc import Iterator
from contextlib import contextmanager

from psycopg import Connection, errors
from psycopg_pool import ConnectionPool

from clinica.erros import traduzir


@contextmanager
def transacao(pool: ConnectionPool) -> Iterator[Connection]:
    """Empresta uma conexao do pool e abre uma transacao."""
    try:
        with pool.connection() as conn, conn.transaction():
            yield conn
    except (errors.IntegrityError, errors.DataError) as e:
        raise traduzir(e) from e
