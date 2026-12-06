
# Clínica Veterinária

Aplicação do Trabalho Prático 3 de **Fundamentos de Banco de Dados (FBD 2026)** — Integração entre PostgreSQL e aplicações Python.

Gerencia tutores, animais e veterinários e registra atendimentos, exames e prescrições a partir do esquema relacional desenvolvido no TP2, com SQL explícito via Psycopg 3, validação com Pydantic, transações controladas pela aplicação e duas interfaces sobre o mesmo núcleo: linha de comando (argparse) e web (FastAPI).

O banco pode ser local, na nuvem ou no Docker. A aplicação utiliza as variáveis de ambiente definidas no arquivo `.env`, mantendo o mesmo código nos três ambientes.

## Pré-requisitos

- [uv](https://docs.astral.sh/uv/): gerencia o projeto, as dependências e o Python.
- Python 3.12, definido no arquivo `.python-version`.
- PostgreSQL 14 ou superior.
- Git.
- Docker e Docker Compose para execução em contêineres.

## Instalação

```bash
git clone https://github.com/LarissaRS/clinica_veterinaria.git
cd clinica_veterinaria
uv sync --locked
cp .env.example .env
```

Edite o `.env` com os dados do servidor PostgreSQL e substitua a senha de exemplo.

O arquivo `uv.lock` registra as versões das dependências, garantindo a reprodução do ambiente de desenvolvimento.

## Onde fica o banco

A aplicação utiliza o servidor indicado pelas variáveis `PG*` do `.env`.

| Modo | Banco | Aplicação |
|---|---|---|
| Local | PostgreSQL instalado na máquina | uv run |
| Nuvem | PostgreSQL em servidor remoto | uv run |
| Docker, somente banco | Contêiner db | uv run |
| Docker completo | Contêiner db | Contêiner app |

As variáveis de conexão são:

```dotenv
PGHOST=localhost
PGPORT=5432
PGDATABASE=clinica_veterinaria
PGUSER=admin_clinica
PGPASSWORD=troque-esta-senha
```

A configuração é carregada pelo módulo `config.py`, utilizando Pydantic Settings.

O arquivo `.env.example` serve como modelo de configuração. O arquivo `.env`, que contém as credenciais reais, não é versionado.

Em servidores remotos que exigem TLS, utilize também `PGSSLMODE=require`.

## Criação do esquema e dados de exemplo

O banco `clinica_veterinaria` utiliza o modelo relacional desenvolvido no TP2.

| Tabela | Finalidade |
|---|---|
| tutor | Cadastro dos responsáveis pelos animais |
| tutor_telefone | Telefones dos tutores |
| animal | Cadastro dos animais |
| veterinario | Cadastro dos profissionais |
| medicamento | Cadastro dos medicamentos |
| consulta | Registro de atendimentos veterinários |
| exame | Exames associados às consultas |
| prescreve | Prescrições de medicamentos |

O esquema também contempla a visão `vw_resumo_atendimentos`.

As entidades principais dos CRUDs utilizam identificadores gerados pelo banco. As chaves naturais, como o CRMV, possuem restrições de unicidade quando aplicável.

As restrições PRIMARY KEY, FOREIGN KEY, UNIQUE e CHECK são nomeadas para facilitar a identificação e tradução dos erros de integridade.

Com o servidor disponível e o banco de destino criado, execute:

```bash
uv run python -m clinica.cli banco criar
uv run python -m clinica.cli banco povoar
```

A criação do esquema ocorre em uma única transação, sem sobrescrever estruturas existentes sem autorização explícita.

O povoamento respeita a ordem das dependências entre tabelas e permite novas execuções sem duplicar os registros.

Os scripts estão disponíveis em `src/clinica/sql/`.

| Arquivo | Finalidade |
|---|---|
| schema.sql | Criação das tabelas, restrições, valores padrão e visões |
| seed.sql | Inserção dos dados de exemplo do TP2 |

O modelo de permissões diferencia os usuários `admin_clinica` e `leitor_clinica`, com permissões administrativas e de leitura, respectivamente.

As senhas reais não fazem parte dos scripts versionados.

## Tudo no Docker

O `compose.yaml` configura dois serviços:

- `db`: servidor PostgreSQL com volume persistente.
- `app`: aplicação Python contendo a API e a CLI.

O Dockerfile utiliza o uv para instalar as dependências registradas no `uv.lock`.

```bash
docker compose up -d
docker compose exec app uv run python -m clinica.cli banco criar
docker compose exec app uv run python -m clinica.cli banco povoar
```

A API fica disponível em:

http://localhost:8000/docs

Para executar somente o banco:

```bash
docker compose up -d db
```

O Docker Compose configura:

- Volume persistente para os dados.
- Variáveis de ambiente.
- Healthcheck do PostgreSQL.
- Inicialização da aplicação após o banco estar saudável.
- Comunicação entre os contêineres pela rede interna.
- Publicação das portas do banco e da API.

Dentro do Docker, a aplicação utiliza `PGHOST=db`. Fora do contêiner, utiliza o endereço definido no `.env`.

Após alterações no código, reconstrua a imagem:

```bash
docker compose up -d --build
```

Para encerrar os serviços sem remover os dados:

```bash
docker compose down
```

O `.dockerignore` impede a inclusão de credenciais, ambientes virtuais, caches e arquivos temporários na imagem.

## Execução pela linha de comando

A aplicação disponibiliza uma interface de linha de comando desenvolvida com argparse.

```bash
uv run python -m clinica.cli --help
```

### Tutores

```bash
uv run python -m clinica.cli tutor create --nome "Ana Silva"

uv run python -m clinica.cli tutor get 1

uv run python -m clinica.cli tutor list --nome Ana --limite 20 --pagina 1

uv run python -m clinica.cli tutor update 1 --nome "Ana Souza"

uv run python -m clinica.cli tutor delete 1
```

### Animais

```bash
uv run python -m clinica.cli animal create --tutor-id 1 --nome Rex --especie Cachorro --sexo M

uv run python -m clinica.cli animal get 1

uv run python -m clinica.cli animal list --limite 20 --pagina 1

uv run python -m clinica.cli animal update 1 --nome Thor

uv run python -m clinica.cli animal delete 1
```

### Veterinários

```bash
uv run python -m clinica.cli veterinario create --nome "Dra. Ana" --crmv "CRMV-CE 1000"

uv run python -m clinica.cli veterinario get 1

uv run python -m clinica.cli veterinario list

uv run python -m clinica.cli veterinario update 1 --especialidade Dermatologia

uv run python -m clinica.cli veterinario delete 1
```

As operações de listagem possuem filtros opcionais e paginação diretamente no banco utilizando LIMIT e OFFSET.

Os cadastros retornam o identificador gerado, enquanto as atualizações modificam apenas os campos informados.

### Atendimentos e relatórios

```bash
uv run python -m clinica.cli atendimento create --help

uv run python -m clinica.cli reports --help

uv run python -m clinica.cli reports resumo-atendimentos

uv run python -m clinica.cli reports veterinarios-atendimentos --minimo 0
```

Exemplo ilustrativo de saída:

```text
Tutor cadastrado com sucesso.
ID: 11
```

Exemplo ilustrativo de relatório:

```text
Veterinário          Total de consultas
Dra. Ana             5
Dr. Carlos           3
Dra. Mariana         0
```

Códigos de saída:

| Código | Significado |
|---|---|
| 0 | Operação realizada com sucesso |
| 1 | Erro de validação ou regra de negócio |
| 2 | Utilização incorreta dos argumentos |
| 3 | Banco de dados indisponível |

## Execução pela web

```bash
uv run fastapi dev src/clinica/api.py
```

O servidor disponibiliza a documentação interativa em:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Principais rotas

| Método e rota | Operação |
|---|---|
| POST /tutores | Cadastrar tutor |
| GET /tutores | Listar tutores |
| GET /tutores/{id} | Consultar tutor |
| PATCH /tutores/{id} | Atualizar tutor |
| DELETE /tutores/{id} | Excluir tutor |
| POST /animais | Cadastrar animal |
| GET /animais | Listar animais |
| GET /animais/{id} | Consultar animal |
| PATCH /animais/{id} | Atualizar animal |
| DELETE /animais/{id} | Excluir animal |
| POST /veterinarios | Cadastrar veterinário |
| GET /veterinarios | Listar veterinários |
| GET /veterinarios/{id} | Consultar veterinário |
| PATCH /veterinarios/{id} | Atualizar veterinário |
| DELETE /veterinarios/{id} | Excluir veterinário |
| POST /atendimentos | Registrar atendimento completo |
| GET /relatorios/{nome} | Executar consulta de negócio |
| GET /relatorios/resumo-atendimentos | Consultar a visão |
| GET /relatorios/veterinarios-atendimentos | Consultar atendimentos por veterinário |

Exemplo de corpo para cadastrar um tutor:

```json
{
    "nome": "Ana Silva"
}
```

Exemplo de listagem com filtros e paginação:

```text
GET /tutores?nome=Ana&limite=20&pagina=1
```

### Respostas HTTP

| Código | Significado |
|---|---|
| 200 | Operação realizada com sucesso |
| 201 | Registro criado |
| 404 | Registro inexistente |
| 409 | Conflito de dados ou referências |
| 422 | Dados inválidos ou regra violada |
| 500 | Erro interno inesperado |

A API utiliza modelos Pydantic para validação das entradas e chama os serviços correspondentes.

Os erros de integridade são traduzidos para mensagens compreensíveis em português, sem expor detalhes internos do banco.

## Consultas de negócio e relatórios

As seis consultas desenvolvidas no TP2 são disponibilizadas pela API e pela CLI.

| Consulta | Objetivo |
|---|---|
| Consulta 01 | Histórico de atendimento de um animal |
| Consulta 02 | Quantidade de consultas por veterinário |
| Consulta 03 | Tipos de exames mais solicitados |
| Consulta 04 | Medicamentos prescritos por especialidade veterinária |
| Consulta 05 | Frequência de atendimento por espécie e raça |
| Consulta 06 | Medicamentos mais prescritos |
| vw_resumo_atendimentos | Resumo consolidado dos atendimentos |
| Veterinários e atendimentos | Total de consultas, incluindo profissionais sem atendimentos |

As consultas são armazenadas em arquivos SQL separados e executadas pelo repositório de relatórios.

Os filtros por identificadores, especialidades e períodos utilizam parâmetros do Psycopg 3.

### Visão de atendimentos

A visão `vw_resumo_atendimentos` reúne:

- Identificação e data da consulta.
- Dados do animal.
- Idade, espécie e raça.
- Identificação do tutor.
- Identificação e especialidade do veterinário.
- Motivo e observações da consulta.
- Quantidade de exames.
- Quantidade de medicamentos prescritos.

### Junção externa e agrupamento

O relatório de veterinários e atendimentos utiliza simultaneamente LEFT JOIN, GROUP BY e HAVING.

O LEFT JOIN permite incluir veterinários que ainda não realizaram consultas.

O GROUP BY agrupa os registros por veterinário.

O HAVING permite filtrar os grupos pela quantidade mínima de atendimentos.

A contagem utiliza o identificador da consulta, em vez de COUNT(*), permitindo representar corretamente os veterinários sem atendimentos.

## Operação transacional

O registro completo de um atendimento veterinário envolve:

1. Registro da consulta.
2. Registro dos exames associados, quando informados.
3. Registro das prescrições de medicamentos, quando informadas.

O serviço valida os dados, verifica a existência dos registros relacionados e aplica as regras de negócio antes de executar as inserções.

Todas as alterações são realizadas dentro de uma única transação.

O COMMIT confirma o atendimento completo.

Caso qualquer etapa falhe, o ROLLBACK desfaz as alterações, impedindo que registros parciais permaneçam no banco.

A operação está disponível tanto pela API quanto pela CLI.

## Validação e tratamento de erros

Os modelos Pydantic verificam:

- Campos obrigatórios.
- Tipos de dados.
- Comprimento mínimo e máximo.
- Formatos permitidos.
- Campos opcionais.
- Campos que não podem ser alterados.

As exceções do PostgreSQL são traduzidas utilizando os nomes das restrições definidas no esquema.

| Erro | Tratamento |
|---|---|
| UNIQUE | Registro duplicado |
| FOREIGN KEY | Referência inexistente ou conflito de relacionamento |
| CHECK | Violação das regras permitidas |
| Registro inexistente | Recurso solicitado não encontrado |

As mensagens apresentadas ao usuário são disponibilizadas em português.

## Testes

```bash
uv run pytest
uv run ruff check .
```

Os testes utilizam Pytest e HTTPX, com um PostgreSQL real separado do banco de desenvolvimento.

Antes de executar os testes de integração, configure as credenciais de um banco exclusivo para testes.

A suíte contempla:

- Cadastro de registros.
- Consulta por identificador.
- Listagem, filtros e paginação.
- Atualização parcial.
- Exclusão.
- Registros inexistentes.
- Validação de entradas.
- Violações de UNIQUE.
- Violações de FOREIGN KEY.
- Violações de CHECK.
- Tradução dos erros.
- Consultas e relatórios.
- Execução bem-sucedida de transações.
- ROLLBACK em caso de falha.
- Funcionamento da API e da CLI.

O teste de atomicidade provoca uma falha após pelo menos uma inserção e verifica que nenhum registro parcial permanece no banco.

Os testes preparam seus próprios dados e realizam a limpeza dos registros utilizados, sem depender dos dados de desenvolvimento.

## Estrutura

```text
clinica_veterinaria/
├── pyproject.toml
├── uv.lock
├── .python-version
├── .env.example
├── .gitignore
├── Dockerfile
├── .dockerignore
├── compose.yaml
├── README.md
├── divisao_tarefas.txt
├── src/
│   └── clinica/
│       ├── __init__.py
│       ├── api.py
│       ├── cli.py
│       ├── config.py
│       ├── db.py
│       ├── banco.py
│       ├── dto.py
│       ├── validacao.py
│       ├── erros.py
│       ├── mensagens.py
│       ├── consultas/
│       │   ├── __init__.py
│       │   ├── tutor_*.sql
│       │   ├── animal_*.sql
│       │   ├── veterinario_*.sql
│       │   ├── atendimento_*.sql
│       │   ├── consulta_01.sql
│       │   ├── consulta_02.sql
│       │   ├── consulta_03.sql
│       │   ├── consulta_04.sql
│       │   ├── consulta_05.sql
│       │   ├── consulta_06.sql
│       │   ├── vw_resumo_atendimentos.sql
│       │   └── rel_veterinarios_atendimentos.sql
│       ├── repositorios/
│       │   ├── __init__.py
│       │   ├── tutor.py
│       │   ├── animal.py
│       │   ├── veterinario.py
│       │   ├── atendimento.py
│       │   └── relatorio.py
│       ├── servicos/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── tutor.py
│       │   ├── animal.py
│       │   ├── veterinario.py
│       │   ├── atendimento.py
│       │   └── relatorio.py
│       └── sql/
│           ├── schema.sql
│           └── seed.sql
└── tests/
    ├── conftest.py
    ├── test_tutor.py
    ├── test_animal.py
    ├── test_veterinario.py
    ├── test_transacoes.py
    ├── test_erros.py
    ├── test_relatorios.py
    ├── test_api.py
    └── test_cli.py
```

## Requisitos da etapa final atendidos

| Requisito | Onde |
|---|---|
| 1. Configuração com uv | pyproject.toml, .python-version e uv.lock |
| 2. Configuração pelo .env | config.py e .env.example |
| 3. Criação do esquema | banco.py e schema.sql |
| 4. Povoamento | banco.py e seed.sql |
| 5. Criar e obter registros | Repositórios e serviços |
| 6. Listar, filtrar e paginar | Consultas com LIMIT e OFFSET |
| 7. Atualizar e remover | Repositórios e serviços |
| 8. CRUD de três entidades | Tutor, Animal e Veterinário |
| 9. Operação transacional | Serviço de atendimento |
| 10. Tradução dos erros | erros.py e mensagens.py |
| 11. Validação Pydantic | dto.py e validacao.py |
| 12. Separação de camadas | Apresentação, serviços e repositórios |
| 13. Consultas e VIEW do TP2 | consultas/ e módulos de relatório |
| 14. LEFT JOIN, GROUP BY e HAVING | Relatório de veterinários e atendimentos |
| 15. CLI com argparse | cli.py |
| 16. API com FastAPI | api.py |
| 17. Testes com pytest | tests/ |
| 18. Documentação | README.md |
| 19. Docker Compose | compose.yaml |
| 20. Dockerfile e execução no contêiner | Dockerfile e .dockerignore |

## Decisões de projeto

- **SQL explícito, sem ORM.** As consultas são armazenadas separadamente e executadas diretamente pelo Psycopg 3.

- **Três camadas.** A apresentação recebe as entradas e chama os serviços; os serviços aplicam as regras de negócio e controlam as transações; os repositórios executam SQL e mapeiam os resultados.

- **Duas interfaces sobre o mesmo núcleo.** A API e a CLI utilizam os mesmos serviços e repositórios, evitando duplicação da lógica de negócio.

- **Banco em qualquer lugar.** A configuração por variáveis de ambiente permite utilizar PostgreSQL local, remoto ou em Docker.

- **Pool de conexões.** O módulo db.py disponibiliza conexões aos serviços e controla sua reutilização e fechamento.

- **Pydantic.** Os modelos distinguem os dados de criação, atualização e resposta, garantindo a validação das informações.

- **Chaves substitutas.** As entidades principais utilizam identificadores gerados pelo banco, preservando a unicidade das chaves naturais relevantes.

- **Restrições nomeadas.** As restrições do PostgreSQL permitem identificar e traduzir os erros de integridade.

- **Consultas parametrizadas.** Os valores externos são enviados como parâmetros, evitando a concatenação insegura de comandos SQL.

- **Transações atômicas.** As operações de negócio são confirmadas integralmente ou desfeitas em caso de falha.

- **Povoamento reproduzível.** Os scripts permitem recriar a estrutura e os dados de exemplo em diferentes ambientes, sem duplicação de registros.

- **Reaproveitamento do TP2.** O modelo relacional, os dados, as consultas e a visão são utilizados como base da aplicação.

- **Reprodutibilidade.** As dependências são gerenciadas pelo uv e registradas no arquivo uv.lock.

- **Segurança das configurações.** As credenciais do PostgreSQL são mantidas fora do código-fonte e do versionamento.

## Limitações conhecidas

- O CRUD completo contempla Tutor, Animal e Veterinário. As demais entidades participam das operações de atendimento e dos relatórios.
- A paginação utiliza LIMIT e OFFSET, que podem apresentar menor eficiência em grandes volumes de dados.
- O projeto possui finalidade acadêmica. Autenticação de usuários da API e implantação em produção não fazem parte do escopo definido.
- A verificação de sobreposição de horários depende da existência de informações de horário e duração no esquema, pois o modelo original registra apenas a data da consulta.

## Referência

Aplicação de referência da disciplina de Fundamentos de Banco de Dados:

[Integração entre PostgreSQL e aplicações Python — FBD 2026](https://github.com/regispires/fbd2026-cli-api)
