from psycopg import Connection, sql
from psycopg.rows import class_row

from clinica.consultas import sql_de
from clinica.dto import AnimalCreate, AnimalResponse

EDITAVEIS = {"tutor_id", "nome", "data_nascimento", "sexo", "especie", "raca"}


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class AnimalRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(AnimalResponse)

    def inserir(self, novo: AnimalCreate) -> int:
        (novo_id,) = self.conn.execute(sql_de("animal_inserir"), novo.model_dump()).fetchone()
        return novo_id

    def obter(self, id: int) -> AnimalResponse | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("animal_por_id"), {"id": id})
            return cur.fetchone()

    def listar(
        self,
        *,
        tutor_id: int | None = None,
        especie: str | None = None,
        sexo: str | None = None,
        nome: str | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[AnimalResponse]:
        conds = []
        lim = max(1, min(limite, 100))
        off = (max(1, pagina) - 1) * lim
        params: dict = {"lim": lim, "off": off}

        if tutor_id is not None:
            conds.append(sql.SQL("tutor_id = %(tutor_id)s"))
            params["tutor_id"] = tutor_id
        if especie is not None:
            conds.append(sql.SQL("especie = %(especie)s"))
            params["especie"] = especie
        if sexo is not None:
            conds.append(sql.SQL("sexo = %(sexo)s"))
            params["sexo"] = sexo
        if nome:
            conds.append(sql.SQL("nome ILIKE %(nome)s"))
            params["nome"] = f"%{_escapar_like(nome)}%"

        where = sql.SQL(" AND ").join(conds) if conds else sql.SQL("TRUE")
        query = sql.SQL(
            "SELECT id, tutor_id, nome, data_nascimento, sexo, especie, raca "
            "FROM animal WHERE {} ORDER BY nome, id LIMIT %(lim)s OFFSET %(off)s"
        ).format(where)

        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(query, params)
            return cur.fetchall()

    def atualizar(self, id: int, mudancas: dict) -> AnimalResponse | None:
        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(c), sql.Placeholder(c)) for c in mudancas
        )
        query = sql.SQL(
            "UPDATE animal SET {} WHERE id = %(id)s "
            "RETURNING id, tutor_id, nome, data_nascimento, sexo, especie, raca"
        ).format(sets)

        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(query, {**mudancas, "id": id})
            return cur.fetchone()

    def remover(self, id: int) -> bool:
        linha = self.conn.execute(sql_de("animal_remover"), {"id": id}).fetchone()
        return linha is not None
