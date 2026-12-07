DELETE FROM veterinario
WHERE id = %(id)s
RETURNING id;
