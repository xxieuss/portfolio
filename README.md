# Portfolio

My personal site, built as a real product: a public page, an admin panel, an API and the infrastructure to run them.

> **Status:** design stage. The code is being added step by step.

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

Requires Docker and Node.js 26.

Start the database:

```bash
cp .env.example .env
docker compose up -d
```

Start the site and open http://localhost:5173:

```bash
cd web
npm ci
npm run dev
```

For now Docker Compose starts only the database. The API, the site and the admin panel will be added to the same file.

### Checks

Run in `web/` before opening a pull request:

| Command | What it does |
|---|---|
| `npm run fix` | Fixes lint and formatting problems where possible |
| `npm run lint` | Checks the code with Oxlint and ESLint |
| `npm run format:check` | Checks formatting with Prettier |
| `npm run build` | Checks types and builds the site into `dist/` |

## Roadmap

- [ ] Public site with sample content
- [ ] API and database
- [ ] Admin panel
- [ ] CI: linting, tests, image builds
- [ ] Server, HTTPS and automated deploys with rollback
- [ ] Monitoring, alerts and a tested backup restore