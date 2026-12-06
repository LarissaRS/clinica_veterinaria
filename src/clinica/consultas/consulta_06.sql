-- CONSULTA 6: Medicamentos mais prescritos

SELECT
    m.id AS id_medicamento,
    m.Nome AS Nome_medicamento,
    m.Principio_ativo,
    COUNT(p.medicamento_id) AS Total_prescricoes

FROM medicamento m

INNER JOIN prescreve p
    ON m.id = p.medicamento_id

GROUP BY
    m.id,
    m.Nome,
    m.Principio_ativo

HAVING COUNT(p.medicamento_id) >= %(minimo)s

ORDER BY Total_prescricoes DESC;
