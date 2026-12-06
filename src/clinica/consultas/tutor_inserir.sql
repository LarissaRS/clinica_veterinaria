-- O banco gera o identificador automaticamente.
INSERT INTO tutor (nome)
VALUES (%(nome)s)
RETURNING id, nome
