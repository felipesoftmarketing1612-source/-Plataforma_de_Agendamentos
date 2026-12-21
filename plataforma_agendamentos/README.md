# Plataforma de Recrutamento Softmarketing

O frontend continua em HTML, CSS e JavaScript. O backend usa FastAPI, SQLAlchemy e PostgreSQL.

## Requisitos

- Python 3.10+
- PostgreSQL 14+

## Configuração

1. Crie um banco PostgreSQL chamado `softmarketing` e um usuário próprio com acesso a ele.
2. Crie e ative um ambiente virtual dentro de `plataforma_agendamentos/backend`.
3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Copie `.env.example` para `.env` no diretório `backend` e ajuste `DATABASE_URL`. Gere uma chave exclusiva para `JWT_SECRET_KEY` (por exemplo, com `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Nunca use a chave de exemplo em produção.
5. Crie o primeiro administrador de forma interativa:

   ```bash
   python -m app.bootstrap_admin
   ```

   O comando solicita o nome, e-mail e senha sem gravá-los no código. Demais recrutadores podem se cadastrar na tela de login, mas só poderão entrar após aprovação do administrador.

## Executar

Em um terminal, a partir de `plataforma_agendamentos/backend`:

```bash
uvicorn app.main:app --reload
```

Em outro terminal, sirva os arquivos do frontend a partir de `plataforma_agendamentos`:

```bash
python -m http.server 5500 --directory frontend
```

Abra `http://localhost:5500/login.html`. A API fica em `http://localhost:8000`; sua documentação interativa está em `http://localhost:8000/docs`. O frontend usa por padrão a porta `8000` no mesmo host; para outra URL, defina `window.SOFTMARKETING_API_URL` antes do script da página. Ajuste `CORS_ORIGINS` no `.env` se o frontend for servido por outra origem.

As tabelas são criadas automaticamente na inicialização e a base começa vazia; os registros fictícios que apareciam no frontend não são inseridos. Para ambientes que já tenham dados, use migrações antes de alterar modelos; `create_all` não modifica tabelas existentes.

## API

- `POST /api/auth/register` cadastra uma conta pendente.
- `POST /api/auth/login` autentica uma conta aprovada e retorna um token Bearer.
- `GET /api/auth/pending` e `PATCH /api/auth/{id}/approve` são operações administrativas.
- `GET /api/recruiters` lista recrutadores aprovados.
- `/api/candidates` oferece `GET`, `POST`, `GET /{id}`, `PATCH /{id}` e `DELETE /{id}`.

Todas as rotas de candidatos e recrutadores exigem autenticação. Os registros de candidatos e entrevistas são persistidos no PostgreSQL; o navegador mantém apenas o token da sessão em `sessionStorage`.
