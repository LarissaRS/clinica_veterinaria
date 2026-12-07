from datetime import date

from psycopg_pool import ConnectionPool

from clinica.erros import DadosInvalidos
from clinica.repositorios.relatorios import RelatoriosRepositorio


class RelatoriosServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def historico_animal(self, animal_id: int) -> list[dict]:
        if animal_id < 1:
            raise DadosInvalidos("O ID do animal deve ser maior que zero.")
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).historico_animal(animal_id)

    def consultas_por_veterinario_periodo(self, inicio: date, fim: date) -> list[dict]:
        if inicio > fim:
            raise DadosInvalidos("A data inicial não pode ser maior que a final.")
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).consultas_por_veterinario_periodo(inicio, fim)

    def tipos_exames_mais_solicitados(self) -> list[dict]:
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).tipos_exames_mais_solicitados()

    def medicamentos_por_especialidade(self, especialidades: list[str]) -> list[dict]:
        if not especialidades:
            raise DadosInvalidos("Informe ao menos uma especialidade.")
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).medicamentos_por_especialidade(especialidades)

    def frequencia_por_especie_raca(self) -> list[dict]:
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).frequencia_por_especie_raca()

    def medicamentos_mais_prescritos(self, minimo: int = 2) -> list[dict]:
        if minimo < 0:
            raise DadosInvalidos("O mínimo não pode ser negativo.")
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).medicamentos_mais_prescritos(minimo)

    def resumo_atendimentos(self) -> list[dict]:
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).resumo_atendimentos()

    def veterinarios_atendimentos(self, minimo: int = 0) -> list[dict]:
        if minimo < 0:
            raise DadosInvalidos("O mínimo não pode ser negativo.")
        with self.pool.connection() as conn:
            return RelatoriosRepositorio(conn).veterinarios_atendimentos(minimo)
