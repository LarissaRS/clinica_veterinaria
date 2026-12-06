DELETE FROM tutor
WHERE id = %(id)s
RETURNING id
