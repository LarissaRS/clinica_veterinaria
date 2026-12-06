MSG = {
    "missing": "campo obrigatório",
    "string_too_short": "deve ter pelo menos {min_length} caractere(s)",
    "string_too_long": "deve ter no máximo {max_length} caracteres",
    "greater_than": "deve ser maior que {gt}",
    "greater_than_equal": "deve ser maior ou igual a {ge}",
    "int_parsing": "número inteiro inválido",
    "date_from_datetime_parsing": "data inválida (use AAAA-MM-DD)",
    "date_parsing": "data inválida (use AAAA-MM-DD)",
    "enum": "valor inválido; valores aceitos: {expected}",
    "literal_error": "valor inválido; valores aceitos: {expected}",
    "value_error": "{error}",
    "extra_forbidden": "campo não permitido",
}


def mensagens(erros: list[dict]) -> list[str]:
    saida = []
    for err in erros:
        campo = ".".join(str(p) for p in err["loc"])
        modelo = MSG.get(err["type"], err["msg"])
        ctx = err.get("ctx", {})
        try:
            texto = modelo.format(**ctx)
        except KeyError:
            texto = err["msg"]
        saida.append(f"{campo}: {texto}" if campo else texto)
    return saida
