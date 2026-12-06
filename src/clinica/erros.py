"""Exceções de domínio, independentes do driver.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""


from psycopg import errors


class ErroDominio(Exception): ...


class Duplicidade(ErroDominio): ...


class ReferenciaInvalida(ErroDominio): ...


class DadosInvalidos(ErroDominio): ...


class RegraViolada(ErroDominio): ...


class NaoEncontrado(ErroDominio):
    def __init__(self, recurso: str, chave):
        super().__init__(f"{recurso} não encontrado: {chave}")
        self.recurso, self.chave = recurso, chave



MENSAGENS = {}


def traduzir(e: errors.Error) -> ErroDominio:
    """Converte erros do banco em excecoes de dominio."""
    if isinstance(e, errors.DataError):
        return DadosInvalidos(
            "Dado invalido: " + (e.diag.message_primary or str(e))
        )

    nome = e.diag.constraint_name or ""
    msg = MENSAGENS.get(nome, "Operacao viola uma regra do banco")

    if isinstance(e, errors.UniqueViolation):
        return Duplicidade(msg)

    if isinstance(e, errors.ForeignKeyViolation):
        return ReferenciaInvalida(msg)

    return DadosInvalidos(msg)
