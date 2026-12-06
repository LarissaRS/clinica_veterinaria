-- Execute em banco descartável após permissoes.sql, como papel autorizado a SET ROLE.
BEGIN;
SET LOCAL ROLE admin_clinica;
INSERT INTO tutor (id, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'Tutor Teste');
INSERT INTO tutor_telefone VALUES (9001, '88999998888');
INSERT INTO animal (id, tutor_id, nome, sexo, especie) OVERRIDING SYSTEM VALUE VALUES (9001, 9001, 'Rex', 'M', 'Cachorro');
INSERT INTO veterinario (id, crmv, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'TESTE-9001', 'Dr. Teste');
INSERT INTO medicamento (id, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'Amoxicilina'), (9002, 'Dipirona');
INSERT INTO consulta (id, animal_id, veterinario_id, data_consulta, motivo) OVERRIDING SYSTEM VALUE VALUES (9001, 9001, 9001, '2026-09-01', 'Vacinação');
INSERT INTO exame (id, consulta_id, data_solicitacao, tipo) OVERRIDING SYSTEM VALUE VALUES (9001, 9001, '2026-09-01', 'Hemograma');
INSERT INTO prescreve VALUES (9001, 9001, '250 mg', '8 em 8 horas', 7);
RESET ROLE;
SET LOCAL ROLE leitor_clinica;
SELECT * FROM prescreve WHERE consulta_id = 9001;
DO $$
BEGIN
    BEGIN
        INSERT INTO tutor (nome) VALUES ('Teste');
        RAISE EXCEPTION 'Teste 1: deveria falhar com insufficient_privilege';
    EXCEPTION WHEN insufficient_privilege THEN
        NULL;
    END;
    BEGIN
        UPDATE animal SET nome = 'Y' WHERE id = 9001;
        RAISE EXCEPTION 'Teste 2: deveria falhar com insufficient_privilege';
    EXCEPTION WHEN insufficient_privilege THEN
        NULL;
    END;
    BEGIN
        DELETE FROM exame WHERE id = 9001;
        RAISE EXCEPTION 'Teste 3: deveria falhar com insufficient_privilege';
    EXCEPTION WHEN insufficient_privilege THEN
        NULL;
    END;
END;
$$;
RESET ROLE;
ROLLBACK;
