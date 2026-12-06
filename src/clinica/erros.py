from psycopg import errors


class ErroDominio(Exception):
    """Exceção base para erros de negócio e integridade."""


class Duplicidade(ErroDominio):
    """Violação de chave única (UNIQUE)."""


class ReferenciaInvalida(ErroDominio):
    """Violação de chave estrangeira (FOREIGN KEY)."""


class DadosInvalidos(ErroDominio):
    """Violação de CHECK, NOT NULL ou tipo inválido."""


class RegraViolada(ErroDominio):
    """Violação de regra de negócio na camada de serviço."""


class NaoEncontrado(ErroDominio):
    """Registro solicitado não existe no banco."""

    def __init__(self, recurso: str, chave):
        super().__init__(f"{recurso} não encontrado: {chave}")
        self.recurso = recurso
        self.chave = chave


MENSAGENS = {
    "uq_veterinario_crmv": "Já existe um veterinário cadastrado com este CRMV.",
    "pk_tutor_telefone": "Este telefone já está cadastrado para este tutor.",
    "fk_tutor_telefone_tutor": "O tutor informado para o telefone não existe.",
    "fk_animal_tutor": "O tutor informado para o animal não existe.",
    "fk_consulta_animal": "O animal informado para a consulta não existe.",
    "fk_consulta_veterinario": "O veterinário informado para a consulta não existe.",
    "fk_exame_consulta": "A consulta informada para o exame não existe.",
    "pk_prescreve": "Este medicamento já foi prescrito nesta consulta.",
    "fk_prescreve_consulta": "A consulta informada para a prescrição não existe.",
    "fk_prescreve_medicamento": "O medicamento informado para a prescrição não existe.",
    "ck_prescreve_duracao_dias": "A duração em dias da prescrição deve ser maior que zero.",
}


def traduzir(erro: errors.Error) -> ErroDominio:
    if isinstance(erro, errors.DataError):
        return DadosInvalidos(
            "Dado inválido: " + (erro.diag.message_primary or str(erro))
        )

    nome = erro.diag.constraint_name or ""

    if isinstance(erro, errors.UniqueViolation):
        msg = MENSAGENS.get(nome, "Já existe um registro com essa informação.")
        return Duplicidade(msg)

    if isinstance(erro, errors.ForeignKeyViolation):
        msg = MENSAGENS.get(nome, "Não foi possível localizar o registro relacionado.")
        return ReferenciaInvalida(msg)

    if isinstance(erro, errors.CheckViolation):
        msg = MENSAGENS.get(nome, "Os dados informados não atendem às regras permitidas.")
        return DadosInvalidos(msg)

    msg = MENSAGENS.get(nome, "A operação viola uma restrição do banco de dados.")
    return DadosInvalidos(msg)
