-- Execute exclusivamente em banco descartável com schema.sql aplicado.
-- psql -v ON_ERROR_STOP=1 -f tests/sql/testes_integridade.sql
BEGIN;
INSERT INTO tutor (id, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'Tutor Teste');
INSERT INTO tutor_telefone VALUES (9001, '88999998888');
INSERT INTO animal (id, tutor_id, nome, sexo, especie) OVERRIDING SYSTEM VALUE VALUES (9001, 9001, 'Rex', 'M', 'Cachorro');
INSERT INTO veterinario (id, crmv, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'TESTE-9001', 'Dr. Teste');
INSERT INTO medicamento (id, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'Amoxicilina'), (9002, 'Dipirona');
INSERT INTO consulta (id, animal_id, veterinario_id, data_consulta, motivo) OVERRIDING SYSTEM VALUE VALUES (9001, 9001, 9001, '2026-09-01', 'Vacinação');
INSERT INTO exame (id, consulta_id, data_solicitacao, tipo) OVERRIDING SYSTEM VALUE VALUES (9001, 9001, '2026-09-01', 'Hemograma');
INSERT INTO prescreve VALUES (9001, 9001, '250 mg', '8 em 8 horas', 7);

DO $$
BEGIN
    BEGIN
        INSERT INTO animal (tutor_id, nome, sexo, especie) VALUES (9001, 'X', 'Z', 'Gato');
        RAISE EXCEPTION 'Teste 1: deveria falhar com invalid_text_representation';
    EXCEPTION WHEN invalid_text_representation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO animal (tutor_id, nome, sexo, especie) VALUES (99999, 'X', 'M', 'Gato');
        RAISE EXCEPTION 'Teste 2: deveria falhar com foreign_key_violation';
    EXCEPTION WHEN foreign_key_violation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO consulta (animal_id, veterinario_id, data_consulta, motivo) VALUES (9001, 99999, '2026-09-01', 'X');
        RAISE EXCEPTION 'Teste 3: deveria falhar com foreign_key_violation';
    EXCEPTION WHEN foreign_key_violation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO tutor (id, nome) OVERRIDING SYSTEM VALUE VALUES (9001, 'Repetido');
        RAISE EXCEPTION 'Teste 4: deveria falhar com unique_violation';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO veterinario (crmv, nome) VALUES ('TESTE-9001', 'Dra. Ana');
        RAISE EXCEPTION 'Teste 5: deveria falhar com unique_violation';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO prescreve VALUES (9001, 9001, '500 mg', 'diária', 5);
        RAISE EXCEPTION 'Teste 6: deveria falhar com unique_violation';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO prescreve VALUES (9001, 99999, '500 mg', 'diária', 5);
        RAISE EXCEPTION 'Teste 7: deveria falhar com foreign_key_violation';
    EXCEPTION WHEN foreign_key_violation THEN
        NULL;
    END;
    BEGIN
        INSERT INTO prescreve VALUES (9001, 9002, '500 mg', 'diária', 0);
        RAISE EXCEPTION 'Teste 8: deveria falhar com check_violation';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$$;

ROLLBACK;
