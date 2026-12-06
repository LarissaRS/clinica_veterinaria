-- CONSULTA 4: Medicamentos prescritos por especialidade veterinária

SELECT
    m.id AS id_medicamento,
    m.Nome AS Nome_medicamento,
    m.Principio_ativo,
    v.Nome AS Nome_veterinario,
    v.Especialidade,
    c.Data_consulta,
    a.Nome AS Nome_animal,
    p.Dosagem,
    p.Frequencia,
    p.Duracao_dias

FROM medicamento m

INNER JOIN prescreve p
    ON m.id = p.medicamento_id

INNER JOIN consulta c
    ON p.consulta_id = c.id

INNER JOIN veterinario v
    ON c.veterinario_id = v.id

INNER JOIN animal a
    ON c.animal_id = a.id

WHERE v.especialidade = ANY(%(especialidades)s::text[])

ORDER BY v.Especialidade, m.Nome;
