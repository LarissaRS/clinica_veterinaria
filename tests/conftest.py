import os
import uuid
from pathlib import Path

import psycopg
import pytest
from dotenv import load_dotenv
from psycopg import sql
from psycopg_pool import ConnectionPool

SCHEMA_SQL = """
CREATE TYPE sexo_animal AS ENUM ('M', 'F');
CREATE TYPE especie_animal AS ENUM ('Cachorro', 'Gato', 'Ave', 'Roedor', 'Réptil', 'Outro');

CREATE TABLE tutor(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    nome VARCHAR(100) NOT NULL,
    CONSTRAINT pk_tutor PRIMARY KEY(id)
);

CREATE TABLE tutor_telefone(
    tutor_id BIGINT NOT NULL,
    telefone VARCHAR(15) NOT NULL,
    CONSTRAINT pk_tutor_telefone PRIMARY KEY(tutor_id, telefone),
    CONSTRAINT fk_tutor_telefone_tutor FOREIGN KEY(tutor_id) REFERENCES tutor(id)
);

CREATE TABLE animal(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    tutor_id BIGINT NOT NULL,
    nome VARCHAR(100) NOT NULL,
    data_nascimento DATE,
    sexo sexo_animal NOT NULL,
    especie especie_animal NOT NULL,
    raca VARCHAR(50),
    CONSTRAINT pk_animal PRIMARY KEY(id),
    CONSTRAINT fk_animal_tutor FOREIGN KEY(tutor_id) REFERENCES tutor(id)
);

CREATE TABLE veterinario(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    crmv VARCHAR(20) NOT NULL,
    nome VARCHAR(100) NOT NULL,
    especialidade VARCHAR(100),
    CONSTRAINT pk_veterinario PRIMARY KEY(id),
    CONSTRAINT uq_veterinario_crmv UNIQUE(crmv)
);

CREATE TABLE medicamento(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    nome VARCHAR(100) NOT NULL,
    principio_ativo VARCHAR(100),
    forma_farmaceutica VARCHAR(50),
    CONSTRAINT pk_medicamento PRIMARY KEY(id)
);

CREATE TABLE consulta(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    animal_id BIGINT NOT NULL,
    veterinario_id BIGINT NOT NULL,
    data_consulta DATE NOT NULL,
    motivo VARCHAR(200) NOT NULL,
    observacoes VARCHAR(500),
    CONSTRAINT pk_consulta PRIMARY KEY(id),
    CONSTRAINT fk_consulta_animal FOREIGN KEY(animal_id) REFERENCES animal(id),
    CONSTRAINT fk_consulta_veterinario FOREIGN KEY(veterinario_id) REFERENCES veterinario(id)
);

CREATE TABLE exame(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    consulta_id BIGINT NOT NULL,
    data_solicitacao DATE NOT NULL,
    tipo VARCHAR(80) NOT NULL,
    resultado VARCHAR(500),
    observacoes VARCHAR(500),
    CONSTRAINT pk_exame PRIMARY KEY(id),
    CONSTRAINT fk_exame_consulta FOREIGN KEY(consulta_id) REFERENCES consulta(id)
);

CREATE TABLE prescreve(
    consulta_id BIGINT NOT NULL,
    medicamento_id BIGINT NOT NULL,
    dosagem VARCHAR(50),
    frequencia VARCHAR(50),
    duracao_dias INT,
    CONSTRAINT pk_prescreve PRIMARY KEY(consulta_id, medicamento_id),
    CONSTRAINT fk_prescreve_consulta FOREIGN KEY(consulta_id) REFERENCES consulta(id),
    CONSTRAINT fk_prescreve_medicamento FOREIGN KEY(medicamento_id) REFERENCES medicamento(id),
    CONSTRAINT ck_prescreve_duracao_dias CHECK(duracao_dias IS NULL OR duracao_dias > 0)
);
"""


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
