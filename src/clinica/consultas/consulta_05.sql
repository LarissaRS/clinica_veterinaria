-- CONSULTA 5: Frequência de atendimento por espécie e raça

SELECT
    a.Especie,
    a.Raca,
    COUNT(c.id) AS Total_consultas,
    ROUND(
        AVG(
            EXTRACT(YEAR FROM AGE(c.Data_consulta, a.Data_nascimento))
        ),
        1
    ) AS Idade_media_anos

FROM animal a

INNER JOIN consulta c
    ON a.id = c.animal_id

GROUP BY
    a.Especie,
    a.Raca

ORDER BY Total_consultas DESC, a.Especie, a.Raca;
