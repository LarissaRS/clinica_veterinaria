from psycopg import errors
from psycopg_pool import ConnectionPool

from clinica.dto import AtendimentoCreate, AtendimentoResponse
from clinica.erros import NaoEncontrado, RegraViolada, traduzir
from clinica.repositorios.animal import AnimalRepositorio
from clinica.repositorios.atendimento import AtendimentoRepositorio

LIMITE_CONSULTAS_DIA = 5


class AtendimentoServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def registrar(self, dados: AtendimentoCreate) -> AtendimentoResponse:
        try:
            with self.pool.connection() as conn, conn.transaction():
                atend_repo = AtendimentoRepositorio(conn)
                animal_repo = AnimalRepositorio(conn)

                if not atend_repo.bloquear_veterinario(dados.veterinario_id):
                    raise NaoEncontrado("veterinário", dados.veterinario_id)

                if animal_repo.obter(dados.animal_id) is None:
                    raise NaoEncontrado("animal", dados.animal_id)

                total_dia = atend_repo.contar_consultas_vet_no_dia(
                    dados.veterinario_id, dados.data_consulta
                )
                if total_dia >= LIMITE_CONSULTAS_DIA:
                    raise RegraViolada(
                        f"Veterinário já atingiu o limite de {LIMITE_CONSULTAS_DIA} "
                        "consultas nesta data."
                    )

                consulta_id = atend_repo.inserir_consulta(dados)

                exames_ids = [
                    atend_repo.inserir_exame(consulta_id, exame) for exame in dados.exames
                ]

                medicamentos_ids = []
                for presc in dados.prescricoes:
                    atend_repo.inserir_prescricao(consulta_id, presc)
                    medicamentos_ids.append(presc.medicamento_id)

                return AtendimentoResponse(
                    consulta_id=consulta_id,
                    exames_ids=exames_ids,
                    medicamentos_ids=medicamentos_ids,
                )
        except errors.IntegrityError as e:
            raise traduzir(e) from e
