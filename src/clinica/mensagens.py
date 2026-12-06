"""Tradução para português dos erros de validação do Pydantic.

Compartilhada pela CLI e pela API.
"""

MSG = {
    "missing": "campo obrigatório",
    "extra_forbidden": "campo não permitido",
    "string_type": "deve ser um texto",
    "string_too_short": "deve ter pelo menos {min_length} caractere(s)",
    "string_too_long": "até {max_length} caracteres",
    "greater_than": "deve ser maior que {gt}",
    "greater_than_equal": "deve ser maior ou igual a {ge}",
    "less_than_equal": "deve ser menor ou igual a {le}",
    "decimal_max_digits": "até {max_digits} dígitos",
    "decimal_max_places": "até {decimal_places} casas",
    "int_parsing": "número inteiro inválido",
    "decimal_parsing": "número decimal inválido",
    "date_from_datetime_parsing": "data inválida (use AAAA-MM-DD)",
    "date_parsing": "data inválida (use AAAA-MM-DD)",
    "enum": "valor inválido; valores aceitos: {expected}",
    "literal_error": "valores aceitos: {expected}",
    "value_error": "{error}",
}


def mensagens(erros: list[dict]) -> list[str]:
    saida = []
    for err in erros:
        campo = ".".join(map(str, err["loc"]))
        modelo = MSG.get(err["type"], err["msg"])
        ctx = err.get("ctx", {})

        try:
            texto = modelo.format(**ctx)
        except (KeyError, ValueError):
            texto = err["msg"]

        texto = texto.replace("' or '", "' ou '")
        saida.append(f"{campo}: {texto}" if campo else texto)

    return saida
