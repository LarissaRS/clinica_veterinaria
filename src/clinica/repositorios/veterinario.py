from psycopg import Connection, sql
from psycopg.rows import class_row

from clinica.consultas import sql_de
from clinica.dto import VeterinarioCreate, VeterinarioResponse

EDITAVEIS = {"crmv", "nome", "especialidade"}


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class VeterinarioRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(VeterinarioResponse)

    def inserir(self, novo: VeterinarioCreate) -> int:
        (novo_id,) = self.conn.execute(sql_de("veterinario_inserir"), novo.model_dump()).fetchone()
        return novo_id

    def obter(self, id: int) -> VeterinarioResponse | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("veterinario_por_id"), {"id": id})
            return cur.fetchone()

    def listar(
        self,
        *,
        nome: str | None = None,
        especialidade: str | None = None,
        crmv: str | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[VeterinarioResponse]:
        conds = []
        lim = max(1, min(limite, 100))
        off = (max(1, pagina) - 1) * lim
        params: dict = {"lim": lim, "off": off}

        if nome:
            conds.append(sql.SQL("nome ILIKE %(nome)s"))
            params["nome"] = f"%{_escapar_like(nome)}%"
        if especialidade:
            conds.append(sql.SQL("especialidade ILIKE %(especialidade)s"))
            params["especialidade"] = f"%{_escapar_like(especialidade)}%"
        if crmv:
            conds.append(sql.SQL("crmv = %(crmv)s"))
            params["crmv"] = crmv

        where = sql.SQL(" AND ").join(conds) if conds else sql.SQL("TRUE")
        query = sql.SQL(
            "SELECT id, crmv, nome, especialidade "
            "FROM veterinario WHERE {} ORDER BY nome, id LIMIT %(lim)s OFFSET %(off)s"
        ).format(where)

        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(query, params)
            return cur.fetchall()

    def atualizar(self, id: int, mudancas: dict) -> VeterinarioResponse | None:
        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(c), sql.Placeholder(c)) for c in mudancas
        )
        query = sql.SQL(
            "UPDATE veterinario SET {} WHERE id = %(id)s RETURNING id, crmv, nome, especialidade"
        ).format(sets)

        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(query, {**mudancas, "id": id})
            return cur.fetchone()

    def remover(self, id: int) -> bool:
        linha = self.conn.execute(sql_de("veterinario_remover"), {"id": id}).fetchone()
        return linha is not None
