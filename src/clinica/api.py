"""Interface web (FastAPI) sobre os mesmos serviços da CLI.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.

Execução em desenvolvimento:

    uv run fastapi dev src/clinica/api.py

Documentação interativa em /docs.
"""

import logging
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from clinica.db import criar_pool
from clinica.dto import (
    AnimalCreate,
    AnimalResponse,
    AnimalUpdate,
    AtendimentoCreate,
    AtendimentoResponse,
    EspecieAnimal,
    SexoAnimal,
    Tutor,
    TutorAlteracao,
    TutorNovo,
    VeterinarioCreate,
    VeterinarioResponse,
    VeterinarioUpdate,
)
from clinica.erros import (
    DadosInvalidos,
    Duplicidade,
    ErroDominio,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraViolada,
)
from clinica.mensagens import mensagens
from clinica.servicos import Servicos

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = criar_pool()

    try:
        app.state.servicos = Servicos(pool)
        yield
    finally:
        pool.close()


app = FastAPI(
    title="Clínica Veterinária",
    lifespan=lifespan,
)


def servicos(request: Request) -> Servicos:
    return request.app.state.servicos


S = Annotated[Servicos, Depends(servicos)]


# ------------------------------------------------------------------ erros
STATUS = {
    NaoEncontrado: 404,
    Duplicidade: 409,
    ReferenciaInvalida: 409,
    DadosInvalidos: 422,
    RegraViolada: 422,
}


@app.exception_handler(ErroDominio)
def erro_dominio(request: Request, e: ErroDominio):
    status = STATUS.get(type(e), 400)
    return JSONResponse({"erros": [str(e)]}, status_code=status)


@app.exception_handler(psycopg.errors.UndefinedTable)
def esquema_ausente(request: Request, e: psycopg.errors.UndefinedTable):
    return JSONResponse(
        {"erros": ["O banco não tem o esquema da aplicação; rode: clinica banco criar"]},
        status_code=503,
    )


@app.exception_handler(RequestValidationError)
def erro_validacao(request: Request, e: RequestValidationError):
    return JSONResponse(
        {"erros": mensagens(e.errors())},
        status_code=422,
    )


@app.exception_handler(ValidationError)
def erro_modelo(request: Request, e: ValidationError):
    return JSONResponse(
        {"erros": mensagens(e.errors())},
        status_code=422,
    )


@app.exception_handler(Exception)
def erro_interno(request: Request, e: Exception):
    logger.error("Erro interno da aplicação", exc_info=e)

    return JSONResponse(
        {"erros": ["Erro interno da aplicação"]},
        status_code=500,
    )


# ------------------------------------------------------------------ tutores
@app.post("/tutores", status_code=201)
def criar_tutor(novo: TutorNovo, s: S) -> Tutor:
    return s.tutores.criar(novo)


@app.get("/tutores")
def listar_tutores(
    s: S,
    nome: str | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[Tutor]:
    return s.tutores.listar(
        nome=nome,
        limite=limite,
        pagina=pagina,
    )


@app.get("/tutores/{id}")
def obter_tutor(id: int, s: S) -> Tutor:
    return s.tutores.obter(id)


@app.patch("/tutores/{id}")
def atualizar_tutor(
    id: int,
    alteracao: TutorAlteracao,
    s: S,
) -> Tutor:
    return s.tutores.atualizar(id, alteracao)


@app.delete("/tutores/{id}", status_code=204)
def remover_tutor(id: int, s: S) -> None:
    s.tutores.remover(id)


# ------------------------------------------------------------------ animais
@app.post("/animais", status_code=201)
def criar_animal(novo: AnimalCreate, s: S) -> AnimalResponse:
    return s.animais.criar(novo)


@app.get("/animais")
def listar_animais(
    s: S,
    tutor_id: Annotated[int | None, Query(gt=0)] = None,
    especie: EspecieAnimal | None = None,
    sexo: SexoAnimal | None = None,
    nome: str | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[AnimalResponse]:
    return s.animais.listar(
        tutor_id=tutor_id,
        especie=especie,
        sexo=sexo,
        nome=nome,
        limite=limite,
        pagina=pagina,
    )


@app.get("/animais/{id}")
def obter_animal(id: int, s: S) -> AnimalResponse:
    return s.animais.obter(id)


@app.patch("/animais/{id}")
def atualizar_animal(
    id: int,
    alteracao: AnimalUpdate,
    s: S,
) -> AnimalResponse:
    return s.animais.atualizar(id, alteracao)


@app.delete("/animais/{id}", status_code=204)
def remover_animal(id: int, s: S) -> None:
    s.animais.remover(id)


# ------------------------------------------------------------------ atendimentos
@app.post("/atendimentos", status_code=201)
def registrar_atendimento(
    dados: AtendimentoCreate,
    s: S,
) -> AtendimentoResponse:
    return s.atendimentos.registrar(dados)


# ------------------------------------------------------------------ veterinarios
@app.post("/veterinarios", status_code=201)
def criar_veterinario(novo: VeterinarioCreate, s: S) -> VeterinarioResponse:
    return s.veterinarios.criar(novo)


@app.get("/veterinarios")
def listar_veterinarios(
    s: S,
    nome: str | None = None,
    especialidade: str | None = None,
    crmv: str | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[VeterinarioResponse]:
    return s.veterinarios.listar(
        nome=nome, especialidade=especialidade, crmv=crmv, limite=limite, pagina=pagina
    )


@app.get("/veterinarios/{id}")
def obter_veterinario(id: int, s: S) -> VeterinarioResponse:
    return s.veterinarios.obter(id)


@app.patch("/veterinarios/{id}")
def atualizar_veterinario(id: int, dados: VeterinarioUpdate, s: S) -> VeterinarioResponse:
    return s.veterinarios.atualizar(id, dados)


@app.delete("/veterinarios/{id}", status_code=204)
def remover_veterinario(id: int, s: S) -> None:
    s.veterinarios.remover(id)


# ------------------------------------------------------------------ relatorios
@app.get("/relatorios/historico-animal")
def historico_animal(animal_id: Annotated[int, Query(gt=0)], s: S) -> list[dict]:
    return s.relatorios.historico_animal(animal_id)


@app.get("/relatorios/consultas-periodo")
def consultas_periodo(inicio: date, fim: date, s: S) -> list[dict]:
    return s.relatorios.consultas_por_veterinario_periodo(inicio, fim)


@app.get("/relatorios/exames-solicitados")
def exames_solicitados(s: S) -> list[dict]:
    return s.relatorios.tipos_exames_mais_solicitados()


@app.get("/relatorios/medicamentos-especialidade")
def medicamentos_especialidade(
    especialidade: Annotated[list[str], Query(min_length=1)], s: S
) -> list[dict]:
    return s.relatorios.medicamentos_por_especialidade(especialidade)


@app.get("/relatorios/frequencia-especie")
def frequencia_especie(s: S) -> list[dict]:
    return s.relatorios.frequencia_por_especie_raca()


@app.get("/relatorios/medicamentos-prescritos")
def medicamentos_prescritos(s: S, minimo: Annotated[int, Query(ge=0)] = 2) -> list[dict]:
    return s.relatorios.medicamentos_mais_prescritos(minimo)


@app.get("/relatorios/resumo-atendimentos")
def resumo_atendimentos(s: S) -> list[dict]:
    return s.relatorios.resumo_atendimentos()


@app.get("/relatorios/veterinarios-atendimentos")
def veterinarios_atendimentos(s: S, minimo: Annotated[int, Query(ge=0)] = 0) -> list[dict]:
    return s.relatorios.veterinarios_atendimentos(minimo)
