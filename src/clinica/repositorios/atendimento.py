from datetime import date

from psycopg import Connection

from clinica.consultas import sql_de
from clinica.dto import AtendimentoCreate, ExameItem, PrescricaoItem


class AtendimentoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def bloquear_veterinario(self, veterinario_id: int) -> bool:
        linha = self.conn.execute(
            sql_de("atendimento_bloquear_vet"), {"id": veterinario_id}
        ).fetchone()
        return linha is not None

    def contar_consultas_vet_no_dia(self, veterinario_id: int, data_consulta: date) -> int:
        (total,) = self.conn.execute(
            sql_de("atendimento_contar_vet_dia"),
            {"veterinario_id": veterinario_id, "data_consulta": data_consulta},
        ).fetchone()
        return total

    def inserir_consulta(self, dados: AtendimentoCreate) -> int:
        params = {
            "animal_id": dados.animal_id,
            "veterinario_id": dados.veterinario_id,
            "data_consulta": dados.data_consulta,
            "motivo": dados.motivo,
            "observacoes": dados.observacoes,
        }
        (consulta_id,) = self.conn.execute(
            sql_de("atendimento_inserir_consulta"), params
        ).fetchone()
        return consulta_id

    def inserir_exame(self, consulta_id: int, exame: ExameItem) -> int:
        params = exame.model_dump() | {"consulta_id": consulta_id}
        (exame_id,) = self.conn.execute(sql_de("atendimento_inserir_exame"), params).fetchone()
        return exame_id

    def inserir_prescricao(self, consulta_id: int, prescricao: PrescricaoItem) -> None:
        params = prescricao.model_dump() | {"consulta_id": consulta_id}
        self.conn.execute(sql_de("atendimento_inserir_prescricao"), params)
