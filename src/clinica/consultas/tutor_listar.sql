SELECT id, nome
FROM tutor
WHERE nome ILIKE %(nome)s
ORDER BY nome, id
LIMIT %(lim)s OFFSET %(off)s
