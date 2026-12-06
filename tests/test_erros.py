from datetime import date

import pytest
from psycopg import errors

from clinica.dto import AnimalCreate
from clinica.erros import DadosInvalidos, Duplicidade, ReferenciaInvalida, traduzir
from clinica.servicos.animal import AnimalServico


def test_erro_foreign_key_traduzido(pool):
    srv = AnimalServico(pool)
    with pytest.raises(ReferenciaInvalida, match="tutor informado"):
        srv.criar(
            AnimalCreate(
                tutor_id=99999,
                nome="Sem Dono",
                sexo="M",
                especie="Gato",
            )
        )


def test_erro_unique_traduzido(pool, dados_base):
    with pytest.raises(Duplicidade, match="CRMV"):
        try:
            with pool.connection() as conn, conn.transaction():
                conn.execute(
                    "INSERT INTO veterinario (crmv, nome) VALUES ('CRMV-CE-1234', 'Outro Vet')"
                )
        except errors.IntegrityError as e:
            raise traduzir(e) from e


def test_erro_check_traduzido(pool, dados_base):
    animal = AnimalServico(pool).criar(
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Nina",
            sexo="F",
            especie="Ave",
        )
    )
    with pytest.raises(DadosInvalidos, match="duração em dias"):
        try:
            with pool.connection() as conn, conn.transaction():
                (cid,) = conn.execute(
                    "INSERT INTO consulta (animal_id, veterinario_id, data_consulta, motivo) "
                    "VALUES (%s, %s, %s, 'Teste') RETURNING id",
                    (animal.id, dados_base["veterinario_id"], date(2026, 12, 4)),
                ).fetchone()
                conn.execute(
                    "INSERT INTO prescreve (consulta_id, medicamento_id, duracao_dias) "
                    "VALUES (%s, %s, 0)",
                    (cid, dados_base["medicamento_id"]),
                )
        except errors.IntegrityError as e:
            raise traduzir(e) from e
