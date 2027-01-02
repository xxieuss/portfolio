# Portfolio

My personal site, built as a real product: a public page, an admin panel, an API and the infrastructure to run them.

**Live site: [kondriuk.me](https://kondriuk.me)**

> **Status:** the public site is live and takes its content from the API. The admin panel comes next.

## Why it's more than a static page

I want to add a new project through a form, without writing markup or redeploying. The site is also where I practise running something in production: automated deploys, monitoring and tested backups.

## Planned stack

| Part | Technology |
|---|---|
| Site and admin panel | Vue, TypeScript |
| API | Python, FastAPI |
| Database | PostgreSQL |
| Infrastructure | Docker Compose, GitHub Actions, Terraform, Ansible |

## Run locally

Requires Docker.

```bash
cp .env.example .env
docker compose up -d --build --wait
```

- Site: http://localhost:8080
- API docs: http://localhost:8000/api/docs

The first start fills the empty database with the content from `api/app/content/`. `docker compose down` stops everything and keeps the data.

### Development

Requires Node.js 26 and [uv](https://docs.astral.sh/uv/). Only the database runs in Docker, the site and the API run on your machine and reload after every change.

Stop their containers and start the database:

```bash
docker compose stop web api
docker compose up -d --wait db
```

API, http://localhost:8000/api/docs:

```bash
cd api
uv run alembic upgrade head
uv run python -m app.seed
uv run uvicorn app.main:app --reload
```

`uv run python -m app.create_admin` creates a local account for the admin panel.

Site, http://localhost:5173. It asks the API for its content, so keep both running:

```bash
cd web
npm ci
npm run dev
```

### Pictures

`POST /api/admin/pictures` takes JPG, PNG and WebP up to 10 MB. The API saves every picture as WebP 480, 960 and 1920 pixels wide, and the browser chooses the size it needs. The files are in the `media` volume, or in `api/media/` when the API runs on your machine. The database keeps only their names.

A picture that nothing uses is deleted a day after the upload, when the next one comes.

### Migrations

The tables are described in `api/app/models.py` and drawn in [docs/database.svg](docs/database.svg). Every change to the models needs an Alembic migration. With the database running, in `api/`:

| Command | What it does |
|---|---|
| `uv run alembic revision --autogenerate -m "<what changes>"` | Writes a migration from the changes in the models |
| `uv run alembic upgrade head` | Applies new migrations |
| `uv run alembic downgrade -1` | Undoes the last one |
| `uv run alembic check` | Checks that the migrations match the models, CI does it too |

Read a new migration before committing it. Alembic takes a renamed column for a deleted one and a new one, and does not notice a changed condition of a check or an index.

On the server migrations only go forward, and the previous version is still working while they run. So a migration has to suit both versions: it only adds, and what is no longer needed goes away in a later release. A migration that has run on the server is never edited or deleted, the next one corrects it.

### Checks

CI runs these checks on every pull request and starts the whole stack. The first command in each table fixes what it can, the others only check.

In `web/`:

| Command | What it does |
|---|---|
| `npm run fix` | Fixes lint and formatting problems |
| `npm run lint` | Checks the code with Oxlint and ESLint |
| `npm run format:check` | Checks formatting with Prettier |
| `npm run build` | Checks types and builds the site into `dist/` |

In `api/`:

| Command | What it does |
|---|---|
| `uv run ruff check --fix && uv run ruff format` | Fixes lint and formatting problems |
| `uv run ruff check` | Checks the code |
| `uv run ruff format --check` | Checks formatting |
| `uv run pytest` | Runs the tests in a separate database, PostgreSQL has to be running |

[gitleaks](https://github.com/gitleaks/gitleaks) looks for passwords and keys before every commit, and CI scans the whole history. Install it and turn the hook on once after cloning:

```bash
git config core.hooksPath .githooks
```

## Server

One Ubuntu 24.04 server, set up with Ansible from `infra/`. Requires Ansible and a new server that lets root in with your SSH key, `~/.ssh/id_ed25519`.

Add the server to `~/.ssh/config`, so that its address stays out of the repository:

```
Host portfolio
  HostName <server IP>
  User anna
```

Then run:

```bash
cd infra
ansible-playbook bootstrap.yml
ansible-playbook server.yml
```

`bootstrap.yml` creates the admin user and runs once per server. `server.yml` does the rest and is safe to run again at any time:

- SSH accepts only keys and never lets root in
- the firewall opens only SSH, HTTP and HTTPS
- security updates install every night
- the `deploy` user can run Docker but has no sudo
- the database password is random, created once and kept only in `.env` on the server

### Cloudflare

The domain uses Cloudflare for DNS, and both records, `@` and `www`, go through its proxy. Three settings matter:

| Setting | Value | Why |
|---|---|---|
| SSL/TLS encryption mode | Full (strict) | Cloudflare checks the certificate that Caddy gets from Let's Encrypt |
| Always Use HTTPS | Off | Let's Encrypt renews this certificate over plain HTTP. Caddy redirects visitors to HTTPS itself |
| Bot Fight Mode | Off | The deploy and uptime checks are bots too |

### Deploys

Every merge to `main` goes to production on its own: CI publishes the images, then runs `infra/deploy.sh` on the server. The script applies new migrations while the old version is still working, starts the new one and waits until everything is healthy and the site answers. If any of this fails, it brings back the previous version and the `deploy` job fails. The log stays on the server:

```bash
ssh deploy@portfolio cat deploy.log
```

You can also switch versions by hand. The database stays as it is, and the choice holds until the next merge:

| Command | What it deploys |
|---|---|
| `ssh deploy@portfolio deploy HEAD~1` | One version back |
| `ssh deploy@portfolio deploy <commit>` | Any commit from `main` |
| `ssh deploy@portfolio deploy origin/main` | The latest version again |

The database of a new server is empty. Fill it once, after the first deploy. The command changes nothing if there is content already:

```bash
ssh deploy@portfolio 'cd portfolio && docker compose exec -T api python -m app.seed'
```

Then create the only account for the admin panel. The command asks for an email and a password. Run it again to change them, this logs out all devices:

```bash
ssh -t deploy@portfolio 'cd portfolio && docker compose exec api python -m app.create_admin'
```

The `deploy` job needs three repository secrets:

| Secret | What it is |
|---|---|
| `DEPLOY_HOST` | IP address of the server |
| `DEPLOY_KNOWN_HOSTS` | Lines about the server from `~/.ssh/known_hosts` |
| `DEPLOY_SSH_KEY` | Private half of `infra/github-actions.pub` |

### Uptime

Every minute the server opens its own site at the public address, both the page and `/api/healthz`, and reports to [healthchecks.io](https://healthchecks.io). After five minutes without reports healthchecks.io writes to Telegram, so a dead server does not go unnoticed.

The ping URL is a secret and is kept only in `.env` on the server:

```bash
ssh deploy@portfolio 'echo "PING_URL=<ping URL>" >> portfolio/.env'
```

## Roadmap

- [x] Public site with sample content
- [ ] API and database
- [ ] Admin panel
- [x] CI: linting, tests, image builds
- [x] Server, HTTPS and automated deploys with rollback
- [ ] Monitoring, alerts and a tested backup restore