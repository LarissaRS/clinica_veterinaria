-- CONSULTA 1: Histórico de atendimento de um animal

SELECT
    a.id AS id_animal,
    a.Nome AS Nome_animal,
    a.Especie,
    a.Raca,
    t.Nome AS Nome_tutor,
    c.id AS id_consulta,
    c.Data_consulta,
    c.Motivo,
    v.Nome AS Nome_veterinario,
    v.Especialidade,
    e.Tipo AS Tipo_exame,
    e.Resultado AS Resultado_exame,
    (
        SELECT STRING_AGG(m.Nome, ', ')
        FROM prescreve p
        INNER JOIN medicamento m
            ON p.medicamento_id = m.id
        WHERE p.consulta_id = c.id
    ) AS Medicamentos_prescritos

FROM animal a

INNER JOIN tutor t
    ON a.tutor_id = t.id

INNER JOIN consulta c
    ON a.id = c.animal_id

INNER JOIN veterinario v
    ON c.veterinario_id = v.id

LEFT JOIN exame e
    ON c.id = e.consulta_id

WHERE a.id = %(animal_id)s

ORDER BY c.Data_consulta DESC;
