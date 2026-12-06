INSERT INTO animal (tutor_id, nome, data_nascimento, sexo, especie, raca)
VALUES (%(tutor_id)s, %(nome)s, %(data_nascimento)s, %(sexo)s, %(especie)s, %(raca)s)
RETURNING id;
