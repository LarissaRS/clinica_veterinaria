from psycopg import errors
from psycopg_pool import ConnectionPool

from clinica.dto import AnimalCreate, AnimalResponse, AnimalUpdate
from clinica.erros import DadosInvalidos, NaoEncontrado, traduzir
from clinica.repositorios.animal import EDITAVEIS, AnimalRepositorio


class AnimalServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, novo: AnimalCreate) -> AnimalResponse:
        try:
            with self.pool.connection() as conn, conn.transaction():
                repo = AnimalRepositorio(conn)
                novo_id = repo.inserir(novo)
                animal = repo.obter(novo_id)
                assert animal is not None
                return animal
        except errors.IntegrityError as e:
            raise traduzir(e) from e

    def obter(self, id: int) -> AnimalResponse:
        with self.pool.connection() as conn:
            animal = AnimalRepositorio(conn).obter(id)
            if animal is None:
                raise NaoEncontrado("animal", id)
            return animal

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
        with self.pool.connection() as conn:
            return AnimalRepositorio(conn).listar(
                tutor_id=tutor_id,
                especie=especie,
                sexo=sexo,
                nome=nome,
                limite=limite,
                pagina=pagina,
            )

    def atualizar(self, id: int, dados: AnimalUpdate) -> AnimalResponse:
        mudancas = dados.model_dump(exclude_unset=True)
        if not mudancas or not mudancas.keys() <= EDITAVEIS:
            raise DadosInvalidos("Informe ao menos um campo válido para atualização.")
        try:
            with self.pool.connection() as conn, conn.transaction():
                animal = AnimalRepositorio(conn).atualizar(id, mudancas)
                if animal is None:
                    raise NaoEncontrado("animal", id)
                return animal
        except errors.IntegrityError as e:
            raise traduzir(e) from e

    def remover(self, id: int) -> None:
        try:
            with self.pool.connection() as conn, conn.transaction():
                if not AnimalRepositorio(conn).remover(id):
                    raise NaoEncontrado("animal", id)
        except errors.IntegrityError as e:
            raise traduzir(e) from e
