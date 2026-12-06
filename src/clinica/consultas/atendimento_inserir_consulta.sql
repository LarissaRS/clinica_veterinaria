INSERT INTO consulta (animal_id, veterinario_id, data_consulta, motivo, observacoes)
VALUES (%(animal_id)s, %(veterinario_id)s, %(data_consulta)s, %(motivo)s, %(observacoes)s)
RETURNING id;
