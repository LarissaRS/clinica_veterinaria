-- CONSULTA 3: Tipos de exames mais solicitados

SELECT
    e.Tipo,
    COUNT(e.id) AS Total_solicitacoes

FROM exame e

GROUP BY e.Tipo

ORDER BY Total_solicitacoes DESC, e.Tipo;
