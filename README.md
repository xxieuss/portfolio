# Portfolio

My personal site, built as a real product: a public page, an admin panel, an API and the infrastructure to run them.

**Live site: [kondriuk.me](https://kondriuk.me)**

> **Status:** the public site is live. The content API and the admin panel come next.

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

`docker compose down` stops everything and keeps the data.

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
uv run uvicorn app.main:app --reload
```

Site, http://localhost:5173:

```bash
cd web
npm ci
npm run dev
```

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
| `uv run pytest` | Runs the tests, no running database needed |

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

Every merge to `main` goes to production on its own: CI publishes the images, then runs `infra/deploy.sh` on the server. The script waits until everything is healthy and the site answers. If that does not happen, it brings back the previous version and the `deploy` job fails. The logs of the failed version stay on the server:

```bash
ssh deploy@portfolio cat failed-deploy.log
```

You can also switch versions by hand. The choice holds until the next merge:

| Command | What it deploys |
|---|---|
| `ssh deploy@portfolio deploy HEAD~1` | One version back |
| `ssh deploy@portfolio deploy <commit>` | Any commit from `main` |
| `ssh deploy@portfolio deploy origin/main` | The latest version again |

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