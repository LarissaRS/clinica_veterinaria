from datetime import date

import pytest

from clinica.dto import (
    AnimalCreate,
    AtendimentoCreate,
    VeterinarioCreate,
    VeterinarioUpdate,
)
from clinica.erros import NaoEncontrado
from clinica.servicos.animal import AnimalServico
from clinica.servicos.atendimento import AtendimentoServico
from clinica.servicos.relatorios import RelatoriosServico
from clinica.servicos.veterinario import VeterinarioServico


def test_crud_veterinario_completo(pool):
    srv = VeterinarioServico(pool)

    criado = srv.criar(
        VeterinarioCreate(
            crmv="CRMV-CE-9999",
            nome="Dr. Pedro",
            especialidade="Ortopedia",
        )
    )
    assert criado.id > 0
    assert srv.obter(criado.id) == criado

    atualizado = srv.atualizar(criado.id, VeterinarioUpdate(especialidade="Cardiologia"))
    assert atualizado.especialidade == "Cardiologia"

    lista = srv.listar(especialidade="Cardio")
    assert len(lista) == 1

    srv.remover(criado.id)
    with pytest.raises(NaoEncontrado):
        srv.obter(criado.id)


def test_relatorio_veterinarios_atendimentos_left_join_having(pool, dados_base):
    vet_sem_consulta = VeterinarioServico(pool).criar(
        VeterinarioCreate(
            crmv="CRMV-CE-0000",
            nome="Dra. Sem Consulta",
            especialidade="Dermatologia",
        )
    )
    animal = AnimalServico(pool).criar(
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Rex",
            sexo="M",
            especie="Cachorro",
        )
    )
    AtendimentoServico(pool).registrar(
        AtendimentoCreate(
            animal_id=animal.id,
            veterinario_id=dados_base["veterinario_id"],
            data_consulta=date(2026, 12, 5),
            motivo="Vacina",
        )
    )

    rel = RelatoriosServico(pool)

    # minimo=0 deve incluir o veterinário sem consultas (LEFT JOIN + COUNT(c.id))
    todos = rel.veterinarios_atendimentos(minimo=0)
    por_id = {r["id_veterinario"]: r["total_consultas"] for r in todos}
    assert por_id[dados_base["veterinario_id"]] == 1
    assert por_id[vet_sem_consulta.id] == 0

    # minimo=1 deve filtrar pelo HAVING e retornar apenas quem tem >= 1 consulta
    com_consulta = rel.veterinarios_atendimentos(minimo=1)
    assert len(com_consulta) == 1
    assert com_consulta[0]["id_veterinario"] == dados_base["veterinario_id"]
