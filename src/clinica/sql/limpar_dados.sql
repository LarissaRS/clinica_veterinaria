-- Remove os dados de exemplo sem destruir o esquema.

TRUNCATE TABLE
    prescreve,
    exame,
    consulta,
    tutor_telefone,
    medicamento,
    animal,
    veterinario,
    tutor
RESTART IDENTITY;
