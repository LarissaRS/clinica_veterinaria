from datetime import date

import pytest

from clinica.dto import AnimalCreate, AtendimentoCreate, ExameItem, PrescricaoItem
from clinica.erros import ReferenciaInvalida, RegraViolada
from clinica.servicos.animal import AnimalServico
from clinica.servicos.atendimento import LIMITE_CONSULTAS_DIA, AtendimentoServico


def test_atendimento_transacional_sucesso(pool, dados_base):
    animal = AnimalServico(pool).criar(
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Luna",
            sexo="F",
            especie="Gato",
        )
    )
    srv = AtendimentoServico(pool)

    resp = srv.registrar(
        AtendimentoCreate(
            animal_id=animal.id,
            veterinario_id=dados_base["veterinario_id"],
            data_consulta=date(2026, 12, 1),
            motivo="Check-up anual",
            exames=[ExameItem(tipo="Hemograma", data_solicitacao=date(2026, 12, 1))],
            prescricoes=[
                PrescricaoItem(
                    medicamento_id=dados_base["medicamento_id"],
                    dosagem="1 comp",
                    frequencia="12/12h",
                    duracao_dias=7,
                )
            ],
        )
    )

    assert resp.consulta_id > 0
    assert len(resp.exames_ids) == 1
    assert resp.medicamentos_ids == [dados_base["medicamento_id"]]


def test_atendimento_rollback_em_falha_parcial(pool, dados_base):
    animal = AnimalServico(pool).criar(
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Mel",
            sexo="F",
            especie="Cachorro",
        )
    )
    srv = AtendimentoServico(pool)

    # A consulta e o exame seriam inseridos antes, mas medicamento_id=99999 falha na FK
    with pytest.raises(ReferenciaInvalida):
        srv.registrar(
            AtendimentoCreate(
                animal_id=animal.id,
                veterinario_id=dados_base["veterinario_id"],
                data_consulta=date(2026, 12, 2),
                motivo="Febre",
                exames=[ExameItem(tipo="Raio-X", data_solicitacao=date(2026, 12, 2))],
                prescricoes=[PrescricaoItem(medicamento_id=99999, duracao_dias=5)],
            )
        )

    # Garante que NADA ficou gravado após o ROLLBACK
    with pool.connection() as conn:
        assert conn.execute("SELECT COUNT(*) FROM consulta").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM exame").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM prescreve").fetchone()[0] == 0


def test_atendimento_limite_diario_veterinario(pool, dados_base):
    animal = AnimalServico(pool).criar(
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Bob",
            sexo="M",
            especie="Cachorro",
        )
    )
    srv = AtendimentoServico(pool)
    dia = date(2026, 12, 3)

    for i in range(LIMITE_CONSULTAS_DIA):
        srv.registrar(
            AtendimentoCreate(
                animal_id=animal.id,
                veterinario_id=dados_base["veterinario_id"],
                data_consulta=dia,
                motivo=f"Consulta {i + 1}",
            )
        )

    with pytest.raises(RegraViolada, match="limite"):
        srv.registrar(
            AtendimentoCreate(
                animal_id=animal.id,
                veterinario_id=dados_base["veterinario_id"],
                data_consulta=dia,
                motivo="Consulta excedente",
            )
        )
