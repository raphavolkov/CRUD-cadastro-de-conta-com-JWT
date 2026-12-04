# CRUD de Cadastro e Autenticação com FastAPI

API REST para cadastro e autenticação de usuários, desenvolvida com Python e FastAPI.

O projeto implementa autenticação JWT com Access Token e Refresh Token, gerenciamento de sessões, histórico de acessos e mecanismos de proteção contra tentativas excessivas de autenticação.

A aplicação possui frontend web em HTML, CSS e JavaScript, backend desenvolvido com FastAPI e persistência de dados com SQLAlchemy. Também está publicada na nuvem, utilizando Cloudflare Pages, Render e Supabase PostgreSQL.

## Aplicação em produção

| Serviço             | Plataforma        | Endereço                                                      |
| ------------------- | ----------------- | ------------------------------------------------------------- |
| Frontend            | Cloudflare Pages  | https://crud-cadastro-de-conta-com-jwt.pages.dev              |
| Backend             | Render            | https://crud-api-bwco.onrender.com                            |
| Documentação da API | FastAPI / Swagger | https://crud-api-bwco.onrender.com/docs                       |
| Repositório         | GitHub            | https://github.com/raphavolkov/CRUD-cadastro-de-conta-com-JWT |

### Arquitetura de produção

- **Cloudflare Pages:** hospedagem do frontend estático.
- **Render:** hospedagem da API desenvolvida com FastAPI.
- **Supabase:** banco de dados PostgreSQL utilizado em produção.
- **GitHub:** versionamento do código-fonte e integração com os serviços de deploy.

O Cloudflare Pages e o Render estão conectados ao repositório GitHub e configurados para acompanhar a branch `deploy/production`. Novas alterações enviadas para essa branch podem iniciar automaticamente novos processos de build e publicação.

## Tecnologias utilizadas

### Backend

- **Python 3.14** — linguagem de programação.
- **FastAPI** — construção da API REST.
- **SQLAlchemy** — ORM e persistência de dados.
- **SQLite** — banco de dados utilizado no ambiente local.
- **PostgreSQL** — banco de dados utilizado em produção.
- **Supabase** — serviço de hospedagem do PostgreSQL.
- **Alembic** — gerenciamento de migrations.
- **Pydantic** — validação e serialização de dados.
- **Python-JOSE** — criação e validação de tokens JWT.
- **pwdlib + Argon2** — hash e verificação de senhas.
- **SlowAPI** — rate limiting.

### Frontend

- HTML5
- CSS3
- JavaScript
- Tailwind CSS

### Infraestrutura e deploy

- **GitHub** — versionamento e integração contínua.
- **Cloudflare Pages** — hospedagem do frontend.
- **Render** — hospedagem do backend.
- **Supabase PostgreSQL** — banco de dados de produção.

### Testes e qualidade

- Pytest
- Pytest-Cov
- Ruff

## Funcionalidades

- Cadastro de usuários.
- Autenticação com e-mail e senha.
- Hash de senhas utilizando Argon2.
- Autenticação baseada em JWT.
- Separação entre Access Token e Refresh Token.
- Renovação e rotação de tokens.
- Armazenamento dos Refresh Tokens em formato hash SHA-256.
- Identificação de tokens por meio de JTI.
- Controle de sessões ativas.
- Restrição de uma sessão ativa por usuário.
- Logout com encerramento da sessão.
- Validação da sessão durante requisições autenticadas.
- Consulta dos dados do usuário autenticado.
- Histórico de acessos com paginação.
- Rate limiting nos endpoints de cadastro, login e renovação de tokens.
- Validação de dados com Pydantic.
- Gerenciamento da estrutura do banco por meio de migrations com Alembic.
- Atualização parcial do próprio cadastro (nome, e-mail e/ou senha).
- Verificação de unicidade do e-mail durante a atualização.
- Revogação das sessões e dos Refresh Tokens ativos quando a senha é alterada.

## Arquitetura do projeto

O backend utiliza uma separação de responsabilidades entre rotas, serviços e repositórios, facilitando a manutenção, organização e evolução da aplicação.

```text
Projeto Login/
│
├── backend/
│   ├── alembic/
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   │
│   ├── app/
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── repositories/
│   │   │   └── auth_repository.py
│   │   ├── routers/
│   │   │   └── auth.py
│   │   ├── services/
│   │   │   └── auth_service.py
│   │   ├── tests/
│   │   ├── database.py
│   │   ├── limiter.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── security.py
│   │
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_auth_integration.py
│   │   ├── test_engine.py
│   │   ├── test_schemas.py
│   │   └── test_security.py
│   │
│   ├── .env.example
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── pytest.ini
│   ├── requirements-dev.txt
│   └── requirements.txt
│
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── imgs/
│   ├── pages/
│   │   ├── dashboard.html
│   │   ├── index.html
│   │   ├── login.html
│   │   ├── profile.html
│   │   └── register.html
│   ├── scripts/
│   │   ├── app.js
│   │   ├── auth.js
│   │   ├── config.js
│   │   └── profile.js
│   └── .prettierrc
│
├── .gitignore
└── README.md
```

### Organização do backend

| Camada       | Responsabilidade                                       |
| ------------ | ------------------------------------------------------ |
| Routers      | Recebem as requisições HTTP e direcionam as operações. |
| Services     | Contêm as regras de negócio.                           |
| Repositories | Centralizam as operações de persistência.              |
| Models       | Definem as entidades e o mapeamento do banco.          |
| Schemas      | Validam os dados de entrada e saída.                   |
| Security     | Gerencia senhas, JWT e autenticação das sessões.       |
| Core         | Centraliza as configurações da aplicação.              |

## Configuração e instalação local

### 1. Pré-requisitos

Antes de começar, instale:

- **Python 3.14** — versão utilizada no desenvolvimento e nos testes do projeto.
- **Git** — para clonar o repositório.
- **Navegador moderno** — para acessar a aplicação.
- **Visual Studio Code** (opcional).

Confira a versão do Python:

```bash
python --version
```

No Linux e macOS:

```bash
python3.14 --version
```

### 2. Clonar o repositório

```bash
git clone https://github.com/raphavolkov/CRUD-cadastro-de-conta-com-JWT.git
cd CRUD-cadastro-de-conta-com-JWT
```

### 3. Criar e ativar o ambiente virtual

Entre no diretório do backend:

```bash
cd backend
```

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Caso o PowerShell bloqueie a ativação:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

**Linux e macOS:**

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

### 4. Instalar as dependências

Com o ambiente virtual ativo:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

### 5. Configurar as variáveis de ambiente

Crie o arquivo `.env` a partir do modelo disponibilizado.

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**Linux e macOS:**

```bash
cp .env.example .env
```

Gere uma chave secreta:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Configure o arquivo `.env` conforme o ambiente utilizado.

Exemplo:

```dotenv
SECRET_KEY=sua_chave_secreta_gerada_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

**Importante:** não utilize o valor de exemplo como chave secreta. A aplicação exige uma chave válida com pelo menos 32 caracteres. O arquivo `.env` contém informações sensíveis e não deve ser enviado ao repositório.

### 6. Criar e atualizar o banco de dados

Com o ambiente virtual ativo e dentro do diretório `backend`, execute:

```bash
alembic upgrade head
```

O comando aplica as migrações pendentes do Alembic e cria ou atualiza a estrutura do banco de dados.

Outros comandos úteis:

```bash
# Consultar a revisão atual
alembic current

# Consultar o histórico de migrações
alembic history

# Criar uma nova migração
alembic revision -m "descricao_da_migration"
```

No ambiente local, o projeto pode utilizar SQLite, conforme a configuração do banco de dados.

Em produção, a persistência é realizada com PostgreSQL hospedado no Supabase, configurado por meio da variável `DATABASE_URL`.

### 7. Iniciar o backend

Ainda no diretório `backend`:

```bash
uvicorn app.main:app --reload
```

A API ficará disponível em:

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### 8. Iniciar o frontend

Abra um novo terminal na raiz do projeto e execute:

```bash
python -m http.server 5500 --directory frontend
```

Acesse:

http://127.0.0.1:5500/pages/index.html

O frontend é composto por arquivos estáticos HTML, CSS e JavaScript. Não é necessário instalar Node.js ou utilizar npm.

**Observação sobre CORS:** o backend precisa permitir a origem utilizada pelo frontend. No ambiente local, as origens configuradas são `http://127.0.0.1:5500` e `http://localhost:5500`.

O endereço da API é definido em `frontend/scripts/config.js`. O arquivo identifica automaticamente o ambiente local ou de produção.

## Deploy em produção

A aplicação está publicada utilizando três serviços independentes, integrados ao GitHub.

### 1. Banco de dados — Supabase

O Supabase fornece o PostgreSQL utilizado pelo backend em produção.

Configurações importantes:

- Banco de dados: PostgreSQL.
- Conexão: configurada por meio de `DATABASE_URL`.
- SSL: exigido na conexão de produção.
- Estrutura do banco: gerenciada pelo Alembic.

A URL de conexão deve ser cadastrada como variável de ambiente no Render, sem ser exposta no código-fonte.

Formato de referência:

```dotenv
DATABASE_URL=postgresql+psycopg://USUARIO:SENHA@HOST:5432/postgres?sslmode=require
```

Nunca publique a senha ou a URL real de conexão no GitHub.

### 2. Backend — Render

O backend FastAPI está hospedado no Render.

**Endereço da API:**

https://crud-api-bwco.onrender.com

**Documentação Swagger:**

https://crud-api-bwco.onrender.com/docs

Configuração utilizada no serviço:

| Configuração   | Valor                                                                      |
| -------------- | -------------------------------------------------------------------------- |
| Tipo           | Web Service                                                                |
| Linguagem      | Python                                                                     |
| Branch         | `deploy/production`                                                        |
| Root Directory | `backend/`                                                                 |
| Build Command  | `pip install -r requirements.txt`                                          |
| Start Command  | `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

As migrations são aplicadas durante a inicialização do serviço, antes de iniciar o servidor Uvicorn.

#### Variáveis de ambiente do Render

As configurações sensíveis são cadastradas no painel do Render, em Environment Variables.

| Variável                      | Finalidade                               |
| ----------------------------- | ---------------------------------------- |
| `DATABASE_URL`                | Conexão com o PostgreSQL do Supabase.    |
| `SECRET_KEY`                  | Chave secreta utilizada na autenticação. |
| `ALGORITHM`                   | Algoritmo de assinatura JWT.             |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tempo de validade do Access Token.       |
| `REFRESH_TOKEN_EXPIRE_DAYS`   | Tempo de validade do Refresh Token.      |
| `CORS_ORIGINS`                | Origens autorizadas a acessar a API.     |

Configuração de referência para CORS:

```dotenv
CORS_ORIGINS=https://crud-cadastro-de-conta-com-jwt.pages.dev
```

Os valores reais das variáveis devem ser configurados diretamente no painel do Render. Segredos não devem ser armazenados no repositório.

### 3. Frontend — Cloudflare Pages

O frontend está hospedado no Cloudflare Pages.

**Endereço da aplicação:**

https://crud-cadastro-de-conta-com-jwt.pages.dev

Configurações utilizadas:

| Configuração           | Valor                                        |
| ---------------------- | -------------------------------------------- |
| Framework preset       | None                                         |
| Repositório            | `raphavolkov/CRUD-cadastro-de-conta-com-JWT` |
| Branch de produção     | `deploy/production`                          |
| Root Directory         | `frontend`                                   |
| Build Output Directory | `dist`                                       |
| Build Command          | Comando de preparação dos arquivos estáticos |

Comando de build utilizado:

```bash
mkdir -p dist && cp pages/index.html pages/login.html pages/register.html pages/dashboard.html pages/profile.html dist/ && cp -R css scripts dist/ && if [ -d imgs ]; then cp -R imgs dist/; fi
```

O processo prepara os arquivos HTML, CSS e JavaScript em um diretório `dist`, que é utilizado como saída da publicação.

Os deploys são integrados ao GitHub e executados automaticamente quando há alterações na branch de produção.

### 4. Configuração do frontend para produção

O arquivo `frontend/scripts/config.js` identifica se a aplicação está sendo executada localmente ou em produção.

Em ambiente local, utiliza:

```text
http://127.0.0.1:8000
```

Em produção, utiliza:

```text
https://crud-api-bwco.onrender.com
```

Essa configuração permite utilizar o mesmo código-fonte nos dois ambientes, sem precisar alterar manualmente o endereço da API a cada publicação.

### 5. Fluxo de publicação

O fluxo de deploy utilizado pelo projeto é:

```text
Desenvolvimento local
        |
        v
      Git
        |
        v
     GitHub
        |
        v
  deploy/production
        |
        +---------------------+
        |                     |
        v                     v
  Cloudflare Pages          Render
        |                     |
        v                     v
     Frontend              FastAPI
                              |
                              v
                       Supabase PostgreSQL
```

O GitHub centraliza o código-fonte, enquanto o Cloudflare Pages e o Render realizam as publicações de forma independente.

## Endpoints da API

Prefixo: `/api/auth`

| Método | Endpoint    | Descrição                                | Autenticação  |
| ------ | ----------- | ---------------------------------------- | ------------- |
| POST   | `/register` | Cadastra um usuário.                     | Não           |
| POST   | `/login`    | Autentica um usuário.                    | Não           |
| GET    | `/me`       | Retorna os dados do usuário autenticado. | Sim           |
| POST   | `/logout`   | Encerra a sessão atual.                  | Sim           |
| POST   | `/refresh`  | Renova os tokens de autenticação.        | Refresh Token |
| GET    | `/logs`     | Consulta o histórico de acessos.         | Sim           |
| PATCH  | `/me`       | Atualiza parcialmente o cadastro.        | Sim           |

### Exemplos de requisições

**Cadastro — POST `/api/auth/register`**

```json
{
  "name": "Usuario Teste",
  "email": "teste@example.com",
  "password": "senha_segura_123"
}
```

**Login — POST `/api/auth/login`**

```json
{
  "email": "teste@example.com",
  "password": "senha_segura_123"
}
```

**Renovação de tokens — POST `/api/auth/refresh`**

```json
{
  "refresh_token": "seu_refresh_token"
}
```

**Atualização de cadastro — PATCH `/api/auth/me`**

É possível enviar um ou mais campos, conforme necessário.

Atualizar nome e e-mail:

```json
{
  "name": "Novo Nome",
  "email": "novo@example.com"
}
```

Atualizar somente a senha:

```json
{
  "password": "nova_senha_segura_123"
}
```

A atualização exige autenticação. O usuário só pode alterar o próprio cadastro. Quando a senha é alterada, as sessões existentes são revogadas e é necessário realizar login novamente.

**Histórico de acessos — GET `/api/auth/logs?page=1&limit=10`**

Os endpoints protegidos utilizam o cabeçalho:

```http
Authorization: Bearer SEU_ACCESS_TOKEN
```

## Segurança

O projeto implementa diferentes mecanismos para proteger a autenticação e o gerenciamento de sessões:

- **Argon2:** armazenamento seguro de senhas por meio de hash.
- **JWT:** tokens assinados para autenticação.
- **Separação de tokens:** Access Token e Refresh Token possuem finalidades distintas.
- **JTI:** identificador único para cada token.
- **SHA-256:** os Refresh Tokens são armazenados em formato hash.
- **Rotação de tokens:** a renovação gera novos tokens e atualiza o registro correspondente.
- **Controle de sessão:** as requisições autenticadas verificam a existência de uma sessão ativa no banco.
- **Restrição de sessão:** impede a manutenção de múltiplas sessões ativas para o mesmo usuário.
- **Logout:** encerra a sessão atual e impede sua reutilização.
- **Rate limiting:** limita tentativas de cadastro, login e renovação de tokens.
- **CORS:** restringe as origens autorizadas a acessar a API.

## Testes automatizados

O projeto utiliza Pytest para testar as funcionalidades e os mecanismos de segurança.

Os testes utilizam um banco SQLite em memória, isolado por execução, evitando interferência no banco de desenvolvimento.

Para executar os testes:

```bash
pytest -q
```

Para verificar a cobertura:

```bash
pytest --cov=app --cov-report=term-missing
```

Para verificar a qualidade do código:

```bash
ruff check .
```

**Resultado da última execução registrada:** 155 testes aprovados.

## Observações

Este projeto foi desenvolvido com finalidade de aprendizado e demonstração de práticas de desenvolvimento backend, organização de código, autenticação, persistência de dados, testes automatizados e publicação de aplicações web.

Apesar dos mecanismos de segurança implementados, antes de utilizar a aplicação em um ambiente comercial ou com dados sensíveis, é necessário revisar aspectos como:

- Armazenamento de tokens no frontend, atualmente realizado com `localStorage`.
- Estratégia de proteção contra ataques XSS e CSRF, conforme o mecanismo de armazenamento escolhido.
- Configuração de CORS para os domínios autorizados.
- Gerenciamento e armazenamento de segredos.
- Configuração de infraestrutura, monitoramento e logs.
- Estratégia de backup e recuperação do banco de dados.

---

Desenvolvido com Python, FastAPI, SQLAlchemy, PostgreSQL e JavaScript.
