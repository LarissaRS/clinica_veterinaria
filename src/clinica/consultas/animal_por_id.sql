SELECT id, tutor_id, nome, data_nascimento, sexo, especie, raca
FROM animal
WHERE id = %(id)s;
