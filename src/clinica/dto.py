"""Objetos de transferência de dados.

Entrada: modelos Pydantic, compartilhados pela CLI e API.
Saída: dataclasses preenchidas por class_row.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""

from dataclasses import dataclass
from typing import Annotated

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
