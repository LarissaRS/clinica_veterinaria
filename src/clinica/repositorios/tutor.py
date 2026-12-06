"""Repositorio de tutores.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""

from psycopg import Connection
from psycopg.rows import class_row

from clinica.consultas import sql_de
from clinica.dto import Tutor, TutorNovo
from clinica.erros import DadosInvalidos

# Lista branca de colunas atualizaveis.
EDITAVEIS = frozenset({"nome"})


class TutorRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(Tutor)

    def inserir(self, novo: TutorNovo) -> Tutor:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(
                sql_de("tutor_inserir"),
                novo.model_dump(),
            )
            return cur.fetchone()

    def obter(self, id: int) -> Tutor | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(
                sql_de("tutor_por_id"),
                {"id": id},
            )
            return cur.fetchone()

    def buscar(
        self,
        *,
        nome: str | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[Tutor]:
        filtro = "%"

        if nome:
            termo = nome.replace("\\", "\\\\")
            termo = termo.replace("%", "\\%").replace("_", "\\_")
            filtro = "%" + termo + "%"

        params = {
            "nome": filtro,
            "lim": limite,
            "off": offset,
        }

        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(
                sql_de("tutor_listar"),
                params,
            ).fetchall()

    def atualizar(self, id: int, mudancas: dict) -> Tutor | None:
        if not mudancas or mudancas.keys() - EDITAVEIS:
            raise DadosInvalidos(
                "Campos invalidos para atualizacao"
            )

        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(
                sql_de("tutor_atualizar"),
                {**mudancas, "id": id},
            ).fetchone()

    def remover(self, id: int) -> bool:
        cur = self.conn.execute(
            sql_de("tutor_remover"),
            {"id": id},
        )
        return cur.fetchone() is not None
