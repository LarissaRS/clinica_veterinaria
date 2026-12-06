-- Dados de demonstração do TP2. Use somente em um banco de exemplo.
-- O chamador controla a transação. IDs existentes não são sobrescritos.
--1. TABELAS FORTES (INDEPENDENTES)--

INSERT INTO tutor (id, nome)
OVERRIDING SYSTEM VALUE
VALUES
(1, 'Carlos Eduardo Almeida'),
(2, 'Ana Beatriz Silveira'),
(3, 'Mariana Costa Mendes'),
(4, 'Rafael Souza Bezerra'),
(5, 'Fernanda Lima Carvalho'),
(6, 'João Pedro Guimarães'),
(7, 'Camila Rocha Farias'),
(8, 'Lucas Martins Oliveira'),
(9, 'Juliana Alves Medeiros'),
(10, 'Thiago Fernandes Melo')
ON CONFLICT (id) DO NOTHING;

INSERT INTO veterinario (id, crmv, nome, especialidade)
OVERRIDING SYSTEM VALUE
VALUES
(1, 'CRMV-CE 1234', 'Dra. Patricia Nogueira', 'Clínica Geral'),
(2, 'CRMV-CE 2345', 'Dr. Roberto Magalhães', 'Ortopedia'),
(3, 'CRMV-CE 3456', 'Dra. Luciana Freitas', 'Dermatologia'),
(4, 'CRMV-CE 4567', 'Dr. Marcelo Azevedo', 'Cardiologia'),
(5, 'CRMV-CE 5678', 'Dra. Renata Vasconcelos', 'Odontologia'),
(6, 'CRMV-CE 6789', 'Dr. Felipe Barros', 'Oncologia'),
(7, 'CRMV-CE 7890', 'Dra. Amanda Teixeira', 'Neurologia'),
(8, 'CRMV-CE 8901', 'Dr. Gustavo Ramos', 'Oftalmologia'),
(9, 'CRMV-CE 9012', 'Dra. Carolina Pires', 'Anestesiologia'),
(10, 'CRMV-CE 0123', 'Dr. Henrique Cavalcante', 'Animais Silvestres')
ON CONFLICT (id) DO NOTHING;

INSERT INTO medicamento (id, nome, principio_ativo, forma_farmaceutica)
OVERRIDING SYSTEM VALUE
VALUES
(1, 'Bravecto', 'Fluralaner', 'Comprimido mastigável'),
(2, 'Apoquel', 'Oclacitinib', 'Comprimido'),
(3, 'NexGard', 'Afoxolaner', 'Comprimido mastigável'),
(4, 'Simparic', 'Sarolaner', 'Comprimido'),
(5, 'Drontal', 'Praziquantel', 'Comprimido'),
(6, 'Meloxican', 'Meloxicam', 'Suspensão oral'),
(7, 'Synulox', 'Amoxicilina', 'Comprimido'),
(8, 'Capstar', 'Nitenpiram', 'Comprimido'),
(9, 'Cerenia', 'Maropitant', 'Injetável'),
(10, 'Oto-Xilodase', 'Neomicina', 'Gota otológica')
ON CONFLICT (id) DO NOTHING;


--2. TABELAS DEPENDENTES (COM CHAVE ESTRANGEIRA)--

INSERT INTO tutor_telefone (tutor_id, telefone)
VALUES
(1, '(85) 98888-1111'),
(2, '(85) 97777-2222'),
(3, '(85) 96666-3333'),
(4, '(85) 95555-4444'),
(5, '(85) 94444-5555'),
(6, '(85) 93333-6666'),
(7, '(85) 92222-7777'),
(8, '(85) 91111-8888'),
(9, '(85) 99999-9999'),
(10, '(85) 90000-0000')
ON CONFLICT (tutor_id, telefone) DO NOTHING;

INSERT INTO animal (id, tutor_id, nome, data_nascimento, sexo, especie, raca)
OVERRIDING SYSTEM VALUE
VALUES
(1, 1, 'Rex', '2020-05-15', 'M', 'Cachorro', 'Golden Retriever'),
(2, 2, 'Mia', '2022-08-10', 'F', 'Gato', 'Siamês'),
(3, 3, 'Thor', '2019-11-20', 'M', 'Cachorro', 'Bulldog Francês'),
(4, 4, 'Nina', '2023-01-05', 'F', 'Cachorro', 'Poodle'),
(5, 5, 'Luna', '2021-04-12', 'F', 'Gato', 'Persa'),
(6, 6, 'Bolinha', '2018-09-30', 'M', 'Cachorro', 'SRD'),
(7, 7, 'Mel', '2022-12-01', 'F', 'Cachorro', 'Shih Tzu'),
(8, 8, 'Simba', '2020-07-25', 'M', 'Gato', 'Maine Coon'),
(9, 9, 'Fred', '2017-03-14', 'M', 'Cachorro', 'Beagle'),
(10, 10, 'Amora', '2021-06-18', 'F', 'Cachorro', 'Labrador')
ON CONFLICT (id) DO NOTHING;


--3. TABELAS DE TRANSAÇÃO E ASSOCIATIVAS--

INSERT INTO consulta (id, animal_id, veterinario_id, data_consulta, motivo, observacoes)
OVERRIDING SYSTEM VALUE
VALUES
(1, 1, 1, '2026-10-01', 'Consulta de rotina', 'Animal saudável, vacinas em dia'),
(2, 2, 3, '2026-10-05', 'Coceira intensa', 'Suspeita de dermatite alérgica'),
(3, 3, 2, '2026-10-10', 'Claudicação pata traseira', 'Possível luxação de patela'),
(4, 4, 1, '2026-10-12', 'Vômito e diarreia', 'Sintomas iniciaram há 2 dias'),
(5, 5, 8, '2026-10-15', 'Secreção ocular', 'Conjuntivite no olho direito'),
(6, 6, 4, '2026-10-18', 'Cansaço fácil', 'Sopro cardíaco grau 2 detectado'),
(7, 7, 5, '2026-10-20', 'Mau hálito crônico', 'Acúmulo severo de tártaro'),
(8, 8, 1, '2026-10-22', 'Apatia, perda de peso e recusa alimentar', 'Solicitado exame de sangue geral'),
(9, 9, 3, '2026-10-25', 'Queda de pelo', 'Tutor relata falhas na pelagem'),
(10, 10, 2, '2026-10-28', 'Mancando após queda', 'Dor à palpação na pata dianteira')
ON CONFLICT (id) DO NOTHING;

INSERT INTO exame (id, consulta_id, data_solicitacao, tipo, resultado, observacoes)
OVERRIDING SYSTEM VALUE
VALUES
(1, 1, '2026-10-01', 'Hemograma', 'Normal', 'Sem alterações'),
(2, 2, '2026-10-05', 'Raspado de Pele', 'Positivo para ácaros', 'Iniciar tratamento'),
(3, 3, '2026-10-10', 'Raio-X Membro Inferior', 'Luxação patelar', 'Avaliar necessidade cirúrgica futuramente'),
(4, 4, '2026-10-12', 'Ultrassom Abdominal', 'Normal', 'Órgãos sem alterações'),
(5, 5, '2026-10-15', 'Teste de Fluoresceína', 'Negativo para úlcera', 'Apenas inflamação conjuntival'),
(6, 6, '2026-10-18', 'Ecocardiograma', 'Insuficiência mitral', 'Monitoramento semestral recomendado'),
(7, 7, '2026-10-20', 'Raio-X Odontológico', 'Perda óssea leve', 'Agendar limpeza'),
(8, 8, '2026-10-22', 'Sorologia FIV/FeLV', 'Negativo', 'Animal livre de vírus'),
(9, 9, '2026-10-25', 'Cultura Fúngica', 'Positivo para fungos', 'Iniciar tratamento antifúngico via oral'),
(10, 10, '2026-10-28', 'Raio-X Membro Superior', 'Sem fraturas', 'Apenas contusão muscular')
ON CONFLICT (id) DO NOTHING;

INSERT INTO prescreve (consulta_id, medicamento_id, dosagem, frequencia, duracao_dias)
VALUES
(1, 1, '1 comprimido', 'Dose única', 90),
(2, 2, '1/2 comprimido', 'A cada 12 horas', 14),
(3, 6, '1 comprimido', 'A cada 24 horas', 5),
(4, 9, '1 comprimido', 'A cada 24 horas', 3),
(5, 10, '2 gotas', 'A cada 8 horas', 7),
(6, 4, '1 comprimido', 'Dose única', 35),
(7, 7, '1 comprimido', 'A cada 12 horas', 7),
(8, 5, '1 comprimido', 'Dose única', 1),
(9, 2, '1 comprimido', 'A cada 24 horas', 10),
(10, 6, '1 comprimido', 'A cada 24 horas', 4)
ON CONFLICT (consulta_id, medicamento_id) DO NOTHING;

-- Ajusta sequências sem retroceder valores já usados. Execute sem escritas concorrentes.
SELECT setval(pg_get_serial_sequence('tutor', 'id'),
    GREATEST((SELECT MAX(id) FROM tutor),
        pg_sequence_last_value(pg_get_serial_sequence('tutor', 'id')::regclass), 1), true);
SELECT setval(pg_get_serial_sequence('veterinario', 'id'),
    GREATEST((SELECT MAX(id) FROM veterinario),
        pg_sequence_last_value(pg_get_serial_sequence('veterinario', 'id')::regclass), 1), true);
SELECT setval(pg_get_serial_sequence('medicamento', 'id'),
    GREATEST((SELECT MAX(id) FROM medicamento),
        pg_sequence_last_value(pg_get_serial_sequence('medicamento', 'id')::regclass), 1), true);
SELECT setval(pg_get_serial_sequence('animal', 'id'),
    GREATEST((SELECT MAX(id) FROM animal),
        pg_sequence_last_value(pg_get_serial_sequence('animal', 'id')::regclass), 1), true);
SELECT setval(pg_get_serial_sequence('consulta', 'id'),
    GREATEST((SELECT MAX(id) FROM consulta),
        pg_sequence_last_value(pg_get_serial_sequence('consulta', 'id')::regclass), 1), true);
SELECT setval(pg_get_serial_sequence('exame', 'id'),
    GREATEST((SELECT MAX(id) FROM exame),
        pg_sequence_last_value(pg_get_serial_sequence('exame', 'id')::regclass), 1), true);
