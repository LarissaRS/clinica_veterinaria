-- Remove as estruturas da clinica veterinaria.
-- Executado somente quando a recriacao for solicitada.

DROP VIEW IF EXISTS vw_resumo_atendimentos;

DROP TABLE IF EXISTS prescreve;
DROP TABLE IF EXISTS exame;
DROP TABLE IF EXISTS consulta;
DROP TABLE IF EXISTS tutor_telefone;
DROP TABLE IF EXISTS medicamento;
DROP TABLE IF EXISTS animal;
DROP TABLE IF EXISTS veterinario;
DROP TABLE IF EXISTS tutor;

DROP TYPE IF EXISTS sexo_animal;
DROP TYPE IF EXISTS especie_animal;
