from datetime import date

from psycopg import Connection
from psycopg.rows import dict_row

from clinica.consultas import sql_de


class RelatoriosRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def _executar(self, nome_sql: str, params: dict | None = None) -> list[dict]:
        with self.conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql_de(nome_sql), params or {})
            return cur.fetchall()

    def historico_animal(self, animal_id: int) -> list[dict]:
        return self._executar("consulta_01", {"animal_id": animal_id})

    def consultas_por_veterinario_periodo(self, inicio: date, fim: date) -> list[dict]:
        return self._executar("consulta_02", {"inicio": inicio, "fim": fim})

    def tipos_exames_mais_solicitados(self) -> list[dict]:
        return self._executar("consulta_03")

    def medicamentos_por_especialidade(self, especialidades: list[str]) -> list[dict]:
        return self._executar("consulta_04", {"especialidades": especialidades})

    def frequencia_por_especie_raca(self) -> list[dict]:
        return self._executar("consulta_05")

    def medicamentos_mais_prescritos(self, minimo: int = 2) -> list[dict]:
        return self._executar("consulta_06", {"minimo": minimo})

    def resumo_atendimentos(self) -> list[dict]:
        return self._executar("vw_resumo_atendimentos")

    def veterinarios_atendimentos(self, minimo: int = 0) -> list[dict]:
        return self._executar("rel_veterinarios_atendimentos", {"minimo": minimo})
