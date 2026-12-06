-- Permissoes do banco de dados da clinica veterinaria.
-- Os usuarios devem ser criados previamente.
-- As senhas sao configuradas fora do repositorio.

DO $$
BEGIN
    EXECUTE format(
        'REVOKE CONNECT ON DATABASE %I FROM PUBLIC',
        current_database()
    );

    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO admin_clinica, leitor_clinica',
        current_database()
    );

    EXECUTE format(
        'GRANT ALL PRIVILEGES ON DATABASE %I TO admin_clinica',
        current_database()
    );
END;
$$;

-- Usuario administrador
GRANT USAGE ON SCHEMA public TO admin_clinica;

GRANT ALL PRIVILEGES
ON ALL TABLES IN SCHEMA public
TO admin_clinica;

GRANT ALL PRIVILEGES
ON ALL SEQUENCES IN SCHEMA public
TO admin_clinica;

-- Usuario de leitura
GRANT USAGE ON SCHEMA public TO leitor_clinica;

GRANT SELECT
ON ALL TABLES IN SCHEMA public
TO leitor_clinica;
