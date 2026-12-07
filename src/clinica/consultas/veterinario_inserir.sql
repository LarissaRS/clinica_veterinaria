INSERT INTO veterinario (crmv, nome, especialidade)
VALUES (%(crmv)s, %(nome)s, %(especialidade)s)
RETURNING id;
