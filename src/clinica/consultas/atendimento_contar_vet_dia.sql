SELECT COUNT(*) FROM consulta
WHERE veterinario_id = %(veterinario_id)s
  AND data_consulta = %(data_consulta)s;
