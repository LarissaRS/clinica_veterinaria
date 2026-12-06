"""Servicos relacionados aos tutores.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""

from psycopg_pool import ConnectionPool

from clinica.dto import Tutor, TutorAlteracao, TutorNovo
from clinica.erros import DadosInvalidos, NaoEncontrado
from clinica.repositorios.tutor import TutorRepositorio
from clinica.servicos.base import transacao

LIMITE_MAXIMO = 100


class TutorServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, novo: TutorNovo) -> Tutor:
        with transacao(self.pool) as conn:
            return TutorRepositorio(conn).inserir(novo)

    def obter(self, id: int) -> Tutor:
        if id < 1:
            raise DadosInvalidos("O ID deve ser maior que zero")

        with transacao(self.pool) as conn:
            tutor = TutorRepositorio(conn).obter(id)

        if tutor is None:
            raise NaoEncontrado("Tutor", id)

        return tutor

    def listar(
        self,
        *,
        nome: str | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[Tutor]:
        if not 1 <= limite <= LIMITE_MAXIMO or pagina < 1:
            raise DadosInvalidos(
                f"Use limite entre 1 e {LIMITE_MAXIMO} "
                "e pagina a partir de 1"
            )

        with transacao(self.pool) as conn:
            return TutorRepositorio(conn).buscar(
                nome=nome,
                limite=limite,
                offset=(pagina - 1) * limite,
            )

    def atualizar(
        self,
        id: int,
        alteracao: TutorAlteracao,
    ) -> Tutor:
        if id < 1:
            raise DadosInvalidos("O ID deve ser maior que zero")

        mudancas = alteracao.model_dump(exclude_unset=True)

        if not mudancas:
            raise DadosInvalidos(
                "Informe ao menos um campo para atualizar"
            )

        with transacao(self.pool) as conn:
            tutor = TutorRepositorio(conn).atualizar(
                id, mudancas
            )

            if tutor is None:
                raise NaoEncontrado("Tutor", id)

            return tutor

    def remover(self, id: int) -> None:
        if id < 1:
            raise DadosInvalidos("O ID deve ser maior que zero")

        with transacao(self.pool) as conn:
            removido = TutorRepositorio(conn).remover(id)

            if not removido:
                raise NaoEncontrado("Tutor", id)
