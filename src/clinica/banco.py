"""Criação do banco, do esquema e carga dos dados de exemplo.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.

São três passos independentes:

1. criar_banco: cria o banco se ele não existir, usando autocommit.
2. criar_esquema: cria tabelas, tipos e visões em uma transação.
3. povoar: carrega os dados de exemplo em uma transação.

Funciona com PostgreSQL local, no Docker ou na nuvem.
"""

from importlib.resources import files

import psycopg
from psycopg import sql

from clinica.erros import RegraViolada

TABELAS = (
    "prescreve",
    "exame",
    "consulta",
    "tutor_telefone",
    "medicamento",
    "animal",
    "veterinario",
    "tutor",
)


def script(nome: str) -> str:
    return files(__package__).joinpath(
        "sql", nome
    ).read_text(encoding="utf-8")


def criar_banco(conninfo: str, nome: str) -> bool:
    """Cria o banco se ele não existir."""
    try:
        with psycopg.connect(conninfo, dbname=nome):
            return False
    except psycopg.OperationalError as erro_destino:
        try:
            adm = psycopg.connect(
                conninfo,
                dbname="postgres",
                autocommit=True,
            )
        except psycopg.OperationalError:
            raise erro_destino from None

        with adm:
            existe = adm.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (nome,),
            ).fetchone()

            if existe:
                raise erro_destino from None

            adm.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(nome)
                )
            )
            return True


def esquema_existe(conn: psycopg.Connection) -> bool:
    return conn.execute(
        "SELECT to_regclass('public.tutor') IS NOT NULL"
    ).fetchone()[0]


def criar_esquema(
    conninfo: str,
    recriar: bool = False,
) -> None:
    """Cria tabelas, tipos e visões. Tudo ou nada."""
    with psycopg.connect(conninfo) as conn, conn.transaction():
        if esquema_existe(conn):
            if not recriar:
                raise RegraViolada(
                    "O esquema já existe; use --recriar "
                    "para apagá-lo e criá-lo de novo"
                )

            conn.execute(script("remover.sql"))

        conn.execute(script("schema.sql"))


def povoar(conninfo: str, limpar: bool = False) -> int:
    """Carrega os dados de exemplo e retorna o total de tutores."""
    with psycopg.connect(conninfo) as conn, conn.transaction():
        if not esquema_existe(conn):
            raise RegraViolada(
                "O esquema não existe; rode antes: "
                "clinica banco criar"
            )

        tem_dados = sql.SQL(" OR ").join(
            sql.SQL(
                "EXISTS (SELECT 1 FROM {})"
            ).format(sql.Identifier(t))
            for t in TABELAS
        )

        if conn.execute(
            sql.SQL("SELECT ") + tem_dados
        ).fetchone()[0]:
            if not limpar:
                raise RegraViolada(
                    "O banco já tem dados; use --limpar "
                    "para substituí-los pelos de exemplo"
                )

            conn.execute(script("limpar_dados.sql"))

        conn.execute(script("seed.sql"))

        return conn.execute(
            "SELECT count(*) FROM tutor"
        ).fetchone()[0]
