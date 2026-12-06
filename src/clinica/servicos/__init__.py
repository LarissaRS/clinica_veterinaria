"""Serviços da aplicação compartilhados pela API e pela CLI."""

from psycopg_pool import ConnectionPool

from clinica.servicos.animal import AnimalServico
from clinica.servicos.atendimento import AtendimentoServico
from clinica.servicos.tutor import TutorServico


class Servicos:
    def __init__(self, pool: ConnectionPool):
        self.tutores = TutorServico(pool)
        self.animais = AnimalServico(pool)
        self.atendimentos = AtendimentoServico(pool)


__all__ = [
    "Servicos",
    "TutorServico",
    "AnimalServico",
    "AtendimentoServico",
]
