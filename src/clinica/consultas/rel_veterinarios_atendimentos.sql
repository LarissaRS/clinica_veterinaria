SELECT v.id AS id_veterinario, v.nome, v.especialidade,
       COUNT(c.id) AS total_consultas
FROM veterinario v
LEFT JOIN consulta c ON c.veterinario_id = v.id
GROUP BY v.id, v.nome, v.especialidade
HAVING COUNT(c.id) >= %(minimo)s
ORDER BY total_consultas DESC, v.id;
