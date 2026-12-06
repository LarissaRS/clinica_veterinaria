from datetime import date

import pytest
from pydantic import ValidationError

from clinica.dto import AnimalCreate, AnimalUpdate
from clinica.erros import NaoEncontrado
from clinica.mensagens import mensagens
from clinica.servicos.animal import AnimalServico


def test_crud_animal_completo(pool, dados_base):
    srv = AnimalServico(pool)

    # Criar
    criado = srv.criar(
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Rex",
            sexo="M",
            especie="Cachorro",
            data_nascimento=date(2022, 5, 10),
            raca="Labrador",
        )
    )
    assert criado.id > 0
    assert criado.nome == "Rex"
    assert criado.especie == "Cachorro"

    # Obter por ID
    obtido = srv.obter(criado.id)
    assert obtido == criado

    # Atualizar parcial (somente nome e raca)
    atualizado = srv.atualizar(criado.id, AnimalUpdate(nome="Rex Junior", raca="Golden"))
    assert atualizado.nome == "Rex Junior"
    assert atualizado.raca == "Golden"
    assert atualizado.especie == "Cachorro"

    # Remover
    srv.remover(criado.id)
    with pytest.raises(NaoEncontrado):
        srv.obter(criado.id)


def test_listar_filtros_e_paginacao(pool, dados_base):
    srv = AnimalServico(pool)
    tid = dados_base["tutor_id"]

    srv.criar(AnimalCreate(tutor_id=tid, nome="Bolinha", sexo="F", especie="Gato"))
    srv.criar(AnimalCreate(tutor_id=tid, nome="Thor", sexo="M", especie="Cachorro"))
    srv.criar(AnimalCreate(tutor_id=tid, nome="Toby", sexo="M", especie="Cachorro"))

    gatos = srv.listar(especie="Gato")
    assert len(gatos) == 1
    assert gatos[0].nome == "Bolinha"

    por_nome = srv.listar(nome="to")
    assert [a.nome for a in por_nome] == ["Toby"]

    pag1 = srv.listar(limite=2, pagina=1)
    pag2 = srv.listar(limite=2, pagina=2)
    assert len(pag1) == 2
    assert len(pag2) == 1


def test_obter_inexistente(pool):
    with pytest.raises(NaoEncontrado):
        AnimalServico(pool).obter(99999)


def test_validacao_pydantic_enum_em_portugues(dados_base):
    with pytest.raises(ValidationError) as exc:
        AnimalCreate(
            tutor_id=dados_base["tutor_id"],
            nome="Zeca",
            sexo="X",
            especie="Dinossauro",
        )
    msgs = mensagens(exc.value.errors())
    assert len(msgs) == 2
    assert any("sexo" in m and "valores aceitos" in m for m in msgs)
    assert any("especie" in m and "valores aceitos" in m for m in msgs)
