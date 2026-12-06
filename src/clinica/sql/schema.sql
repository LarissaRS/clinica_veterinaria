-- Execute no banco de destino. A transação é controlada pelo chamador.
CREATE TYPE sexo_animal AS ENUM ('M', 'F');

CREATE TYPE especie_animal AS ENUM ('Cachorro', 'Gato', 'Ave', 'Roedor', 'Réptil', 'Outro');

CREATE TABLE tutor(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    nome VARCHAR(100) NOT NULL,
    CONSTRAINT pk_tutor PRIMARY KEY(id)
);

CREATE TABLE tutor_telefone(
    tutor_id BIGINT NOT NULL,
    telefone VARCHAR(15) NOT NULL,
    CONSTRAINT pk_tutor_telefone PRIMARY KEY(tutor_id, telefone),
    CONSTRAINT fk_tutor_telefone_tutor FOREIGN KEY(tutor_id) REFERENCES tutor(id)
);

CREATE TABLE animal(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    tutor_id BIGINT NOT NULL,
    nome VARCHAR(100) NOT NULL,
    data_nascimento DATE,
    sexo sexo_animal NOT NULL,
    especie especie_animal NOT NULL,
    raca VARCHAR(50),
    CONSTRAINT pk_animal PRIMARY KEY(id),
    CONSTRAINT fk_animal_tutor FOREIGN KEY(tutor_id) REFERENCES tutor(id)
);

CREATE TABLE veterinario(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    crmv VARCHAR(20) NOT NULL,
    nome VARCHAR(100) NOT NULL,
    especialidade VARCHAR(100),
    CONSTRAINT pk_veterinario PRIMARY KEY(id),
    CONSTRAINT uq_veterinario_crmv UNIQUE(crmv)
);

CREATE TABLE medicamento(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    nome VARCHAR(100) NOT NULL,
    principio_ativo VARCHAR(100),
    forma_farmaceutica VARCHAR(50),
    CONSTRAINT pk_medicamento PRIMARY KEY(id)
);

CREATE TABLE consulta(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    animal_id BIGINT NOT NULL,
    veterinario_id BIGINT NOT NULL,
    data_consulta DATE NOT NULL,
    motivo VARCHAR(200) NOT NULL,
    observacoes VARCHAR(500),
    CONSTRAINT pk_consulta PRIMARY KEY(id),
    CONSTRAINT fk_consulta_animal FOREIGN KEY(animal_id) REFERENCES animal(id),
    CONSTRAINT fk_consulta_veterinario FOREIGN KEY(veterinario_id) REFERENCES veterinario(id)
);

CREATE TABLE exame(
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    consulta_id BIGINT NOT NULL,
    data_solicitacao DATE NOT NULL,
    tipo VARCHAR(80) NOT NULL,
    resultado VARCHAR(500),
    observacoes VARCHAR(500),
    CONSTRAINT pk_exame PRIMARY KEY(id),
    CONSTRAINT fk_exame_consulta FOREIGN KEY(consulta_id) REFERENCES consulta(id)
);

CREATE TABLE prescreve(
    consulta_id BIGINT NOT NULL,
    medicamento_id BIGINT NOT NULL,
    dosagem VARCHAR(50),
    frequencia VARCHAR(50),
    duracao_dias INT,
    CONSTRAINT pk_prescreve PRIMARY KEY(consulta_id, medicamento_id),
    CONSTRAINT fk_prescreve_consulta FOREIGN KEY(consulta_id) REFERENCES consulta(id),
    CONSTRAINT fk_prescreve_medicamento FOREIGN KEY(medicamento_id) REFERENCES medicamento(id),
    CONSTRAINT ck_prescreve_duracao_dias CHECK(duracao_dias IS NULL OR duracao_dias > 0)
);

CREATE VIEW vw_resumo_atendimentos AS

SELECT
    c.id AS id_consulta,
    c.Data_consulta,

    a.id AS id_animal,
    a.Nome AS Nome_animal,
    a.Especie,
    a.Raca,

    EXTRACT(
        YEAR FROM AGE(c.Data_consulta, a.Data_nascimento)
    )::INTEGER AS Idade_animal_anos,

    t.id AS id_tutor,
    t.Nome AS Nome_tutor,

    v.id AS id_veterinario,
    v.Nome AS Nome_veterinario,
    v.Especialidade,

    c.Motivo,
    c.Observacoes,

    COALESCE(e.Total_exames, 0) AS Total_exames,

    COALESCE(p.Total_medicamentos, 0) AS Total_medicamentos

FROM consulta c

INNER JOIN animal a
    ON c.animal_id = a.id

INNER JOIN tutor t
    ON a.tutor_id = t.id

INNER JOIN veterinario v
    ON c.veterinario_id = v.id

LEFT JOIN (
    SELECT
        consulta_id,
        COUNT(*) AS Total_exames
    FROM exame
    GROUP BY consulta_id
) e
    ON c.id = e.consulta_id

LEFT JOIN (
    SELECT
        consulta_id,
        COUNT(*) AS Total_medicamentos
    FROM prescreve
    GROUP BY consulta_id
) p
    ON c.id = p.consulta_id;
