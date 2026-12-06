# Scripts do banco

- `schema.sql`: execute em banco de destino existente, vazio, em uma transação. Não remove estruturas.
- `seed.sql`: dados de demonstração do TP2, com IDs preservados. Execute em uma transação, sem escritas concorrentes, exclusivamente em banco de exemplo. Repetir a carga não altera registros com os mesmos IDs; não é um mecanismo de migração ou sincronização de dados reais. As alterações finais do TP2 estão incorporadas aos INSERTs.
- `permissoes.sql`: opcional, executado por administrador após criar localmente os papéis `admin_clinica` e `leitor_clinica`, com senhas fora do Git. Revoga CONNECT de PUBLIC no banco da clínica, conforme o TP2.

Com o PostgreSQL configurado e conectado ao banco correto, por exemplo:

```bash
psql -v ON_ERROR_STOP=1 -1 -f src/clinica/sql/schema.sql
psql -v ON_ERROR_STOP=1 -1 -f src/clinica/sql/seed.sql
```

O `psql` utiliza variáveis PG* exportadas no ambiente, não lê `.env` automaticamente. A criação do banco, configuração das conexões e integração com Python ficam em etapas posteriores.

As consultas em `consultas/` usam parâmetros nomeados do Psycopg 3 quando há filtros; ainda precisam ser integradas e testadas pelos serviços. Os testes SQL em `tests/sql/` destinam-se a um banco descartável. Não substituem a suíte Pytest.
