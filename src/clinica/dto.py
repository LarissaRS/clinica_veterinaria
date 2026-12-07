"""Objetos de transferência de dados.

Entrada: modelos Pydantic, compartilhados pela CLI e API.
Saída: dataclasses preenchidas por class_row.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""

from dataclasses import dataclass
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ENTRADA = ConfigDict(
    frozen=True,
    str_strip_whitespace=True,
    extra="forbid",
)

Id = Annotated[int, Field(gt=0)]
NomeTutor = Annotated[str, Field(min_length=1, max_length=100)]


# ------------------------------------------------------------------ entrada
class TutorNovo(BaseModel):
    model_config = ENTRADA

    nome: NomeTutor


class TutorAlteracao(BaseModel):
    """Atualização parcial dos dados do tutor."""

    model_config = ENTRADA

    nome: NomeTutor | None = None

    @field_validator("nome")
    @classmethod
    def nome_valido(cls, v: str | None) -> str:
        if v is None:
            raise ValueError("O nome do tutor não pode ser nulo")
        return v


# ------------------------------------------------------------------ saída
@dataclass(frozen=True, slots=True)
class Tutor:
    id: int
    nome: str


SexoAnimal = Literal["M", "F"]
EspecieAnimal = Literal["Cachorro", "Gato", "Ave", "Roedor", "Réptil", "Outro"]


# Nomes alternativos para compatibilidade entre os módulos.
TutorCreate = TutorNovo
TutorUpdate = TutorAlteracao
TutorResponse = Tutor


# ---------- ANIMAL ----------
class AnimalCreate(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    tutor_id: Id
    nome: Annotated[str, Field(min_length=1, max_length=100)]
    sexo: SexoAnimal
    especie: EspecieAnimal
    data_nascimento: date | None = None
    raca: Annotated[str | None, Field(max_length=50)] = None

    @field_validator("data_nascimento")
    @classmethod
    def data_nao_futura(cls, v: date | None) -> date | None:
        if v is not None and v > date.today():
            raise ValueError("a data de nascimento não pode ser no futuro")
        return v


class AnimalUpdate(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    tutor_id: Id | None = None
    nome: Annotated[str | None, Field(min_length=1, max_length=100)] = None
    sexo: SexoAnimal | None = None
    especie: EspecieAnimal | None = None
    data_nascimento: date | None = None
    raca: Annotated[str | None, Field(max_length=50)] = None

    @field_validator("data_nascimento")
    @classmethod
    def data_nao_futura(cls, v: date | None) -> date | None:
        if v is not None and v > date.today():
            raise ValueError("a data de nascimento não pode ser no futuro")
        return v


@dataclass(frozen=True, slots=True)
class AnimalResponse:
    id: int
    tutor_id: int
    nome: str
    data_nascimento: date | None
    sexo: str
    especie: str
    raca: str | None


# ---------- VETERINÁRIO ----------
class VeterinarioCreate(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    crmv: Annotated[str, Field(min_length=3, max_length=20)]
    nome: Annotated[str, Field(min_length=2, max_length=100)]
    especialidade: Annotated[str | None, Field(max_length=100)] = None


class VeterinarioUpdate(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    crmv: Annotated[str | None, Field(min_length=3, max_length=20)] = None
    nome: Annotated[str | None, Field(min_length=2, max_length=100)] = None
    especialidade: Annotated[str | None, Field(max_length=100)] = None


@dataclass(frozen=True, slots=True)
class VeterinarioResponse:
    id: int
    crmv: str
    nome: str
    especialidade: str | None


# ---------- OPERAÇÃO TRANSACIONAL (ATENDIMENTO COMPLETO) ----------
class ExameItem(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    tipo: Annotated[str, Field(min_length=2, max_length=80)]
    data_solicitacao: date
    resultado: Annotated[str | None, Field(max_length=500)] = None
    observacoes: Annotated[str | None, Field(max_length=500)] = None


class PrescricaoItem(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    medicamento_id: Id
    dosagem: Annotated[str | None, Field(max_length=50)] = None
    frequencia: Annotated[str | None, Field(max_length=50)] = None
    duracao_dias: Annotated[int | None, Field(gt=0)] = None


class AtendimentoCreate(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    animal_id: Id
    veterinario_id: Id
    data_consulta: date
    motivo: Annotated[str, Field(min_length=3, max_length=200)]
    observacoes: Annotated[str | None, Field(max_length=500)] = None
    exames: list[ExameItem] = Field(default_factory=list)
    prescricoes: list[PrescricaoItem] = Field(default_factory=list)


@dataclass(frozen=True, slots=True)
class AtendimentoResponse:
    consulta_id: int
    exames_ids: list[int]
    medicamentos_ids: list[int]
