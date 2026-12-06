"""Exceções de domínio, independentes do driver.

Adaptado do projeto fbd2026-cli-api do professor Regis Pires.
"""


class ErroDominio(Exception): ...


class Duplicidade(ErroDominio): ...


class ReferenciaInvalida(ErroDominio): ...


class DadosInvalidos(ErroDominio): ...


class RegraViolada(ErroDominio): ...


class NaoEncontrado(ErroDominio):
    def __init__(self, recurso: str, chave):
        super().__init__(f"{recurso} não encontrado: {chave}")
        self.recurso, self.chave = recurso, chave
