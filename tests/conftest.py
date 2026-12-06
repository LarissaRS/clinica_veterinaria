import os
import uuid
from pathlib import Path

import psycopg
import pytest
from dotenv import load_dotenv
from psycopg import sql
from psycopg_pool import ConnectionPool

from clinica.banco import script

SCHEMA_SQL = script("schema.sql")


@pytest.fixture(scope="session")
def pool():
    load_dotenv(Path.cwd() / ".env", override=False)
    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    user = os.getenv("PGUSER", "postgres")
    password = os.getenv("PGPASSWORD", "")

    db_teste = f"clinica_teste_{uuid.uuid4().hex[:8]}"
    admin_dsn = f"host={host} port={port} dbname=postgres user={user} password={password}"
    teste_dsn = f"host={host} port={port} dbname={db_teste} user={user} password={password}"

    with psycopg.connect(admin_dsn, autocommit=True) as adm:
        adm.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_teste)))

    try:
        with psycopg.connect(teste_dsn) as conn:
            conn.execute(SCHEMA_SQL)

        p = ConnectionPool(conninfo=teste_dsn, min_size=1, max_size=5, open=False)
        p.open(wait=True)
        yield p
        p.close()
    finally:
        with psycopg.connect(admin_dsn, autocommit=True) as adm:
            adm.execute(
                sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(db_teste))
            )


@pytest.fixture(autouse=True)
def limpar_tabelas(pool):
    yield
    with pool.connection() as conn, conn.transaction():
        conn.execute(
            "TRUNCATE prescreve, exame, consulta, medicamento, veterinario, "
            "animal, tutor_telefone, tutor RESTART IDENTITY CASCADE"
        )


@pytest.fixture
def dados_base(pool):
    with pool.connection() as conn, conn.transaction():
        (tutor_id,) = conn.execute(
            "INSERT INTO tutor (nome) VALUES ('Carlos Silva') RETURNING id"
        ).fetchone()
        (vet_id,) = conn.execute(
            "INSERT INTO veterinario (crmv, nome, especialidade) "
            "VALUES ('CRMV-CE-1234', 'Dra. Ana', 'Clínica Geral') RETURNING id"
        ).fetchone()
        (med_id,) = conn.execute(
            "INSERT INTO medicamento (nome, principio_ativo, forma_farmaceutica) "
            "VALUES ('Amoxicilina', 'Amoxicilina', 'Comprimido') RETURNING id"
        ).fetchone()
    return {"tutor_id": tutor_id, "veterinario_id": vet_id, "medicamento_id": med_id}
