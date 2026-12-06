INSERT INTO exame (consulta_id, data_solicitacao, tipo, resultado, observacoes)
VALUES (%(consulta_id)s, %(data_solicitacao)s, %(tipo)s, %(resultado)s, %(observacoes)s)
RETURNING id;
