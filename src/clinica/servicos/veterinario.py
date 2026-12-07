from psycopg import errors
from psycopg_pool import ConnectionPool

from clinica.dto import VeterinarioCreate, VeterinarioResponse, VeterinarioUpdate
from clinica.erros import DadosInvalidos, NaoEncontrado, traduzir
from clinica.repositorios.veterinario import EDITAVEIS, VeterinarioRepositorio


class VeterinarioServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, novo: VeterinarioCreate) -> VeterinarioResponse:
        try:
            with self.pool.connection() as conn, conn.transaction():
                repo = VeterinarioRepositorio(conn)
                novo_id = repo.inserir(novo)
                vet = repo.obter(novo_id)
                assert vet is not None
                return vet
        except errors.IntegrityError as e:
            raise traduzir(e) from e

    def obter(self, id: int) -> VeterinarioResponse:
        with self.pool.connection() as conn:
            vet = VeterinarioRepositorio(conn).obter(id)
            if vet is None:
                raise NaoEncontrado("veterinário", id)
            return vet

    def listar(
        self,
        *,
        nome: str | None = None,
        especialidade: str | None = None,
        crmv: str | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[VeterinarioResponse]:
        with self.pool.connection() as conn:
            return VeterinarioRepositorio(conn).listar(
                nome=nome,
                especialidade=especialidade,
                crmv=crmv,
                limite=limite,
                pagina=pagina,
            )

    def atualizar(self, id: int, dados: VeterinarioUpdate) -> VeterinarioResponse:
        mudancas = dados.model_dump(exclude_unset=True)
        if not mudancas or not mudancas.keys() <= EDITAVEIS:
            raise DadosInvalidos("Informe ao menos um campo válido para atualização.")
        try:
            with self.pool.connection() as conn, conn.transaction():
                vet = VeterinarioRepositorio(conn).atualizar(id, mudancas)
                if vet is None:
                    raise NaoEncontrado("veterinário", id)
                return vet
        except errors.IntegrityError as e:
            raise traduzir(e) from e

    def remover(self, id: int) -> None:
        try:
            with self.pool.connection() as conn, conn.transaction():
                if not VeterinarioRepositorio(conn).remover(id):
                    raise NaoEncontrado("veterinário", id)
        except errors.IntegrityError as e:
            raise traduzir(e) from e
