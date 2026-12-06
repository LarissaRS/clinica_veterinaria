DELETE FROM animal
WHERE id = %(id)s
RETURNING id;
