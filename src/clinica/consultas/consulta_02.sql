-- CONSULTA 2: Quantidade de consultas por veterinário

SELECT
    v.id AS id_veterinario,
    v.Nome AS Nome_veterinario,
    v.Especialidade,
    COUNT(c.id) AS Total_consultas

FROM veterinario v

LEFT JOIN consulta c
    ON v.id = c.veterinario_id
    AND c.Data_consulta BETWEEN %(inicio)s AND %(fim)s

GROUP BY
    v.id,
    v.Nome,
    v.Especialidade

ORDER BY Total_consultas DESC;
