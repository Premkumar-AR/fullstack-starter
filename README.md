# DeepSense Fullstack Starter

A Django Ninja API, PostgreSQL and a TanStack Start React frontend for new projects and public demos. The same NGINX gateway serves the React application at `/`, the API at `/api/v1/` and Django admin at `/django-admin/`. The authenticated dashboard uses the generated TypeScript client. Argon2 passwords, JWT login, password recovery, React Email, Mailpit, Django admin and the upstream tests are included.

## Run the starter on Windows

For the full container stack, install Git, Python 3.9+ for the setup scripts, and Docker Desktop with the Linux engine running. Run the following in PowerShell from the repository root. Django, Node and Bun run inside the containers.

```powershell
python scripts/setup-env.py
docker compose build
docker compose up -d --wait db mailpit
docker compose run --rm backend python manage.py migrate --noinput
docker compose run --rm backend python manage.py create_initial_data
docker compose up -d --wait proxy
```

Open [the app](http://localhost), [the sample demo](http://localhost/architecture), [API docs](http://localhost/api/v1/docs), [Django admin](http://localhost/django-admin/) or [the local mail inbox](http://localhost:8025). The initial admin email and password are in your ignored root `.env`. Stop the stack with `docker compose down`. The named volume retains development data.

### Run Django and Vite natively

Install uv, Bun (the container build pins 1.3.12) and Node 22.12+ or 24 LTS. uv provisions Python 3.14 for Django. Use two terminals. The commands below use Compose for PostgreSQL and Mailpit. Developers who already run these services locally can omit the Compose command and set `DATABASE_URL`, `SMTP_HOST`, `SMTP_PORT` and `SMTP_TLS` in the ignored root `.env` to match their local services. When switching from the full stack, stop it first to free the ports.

```powershell
python scripts/setup-env.py
docker compose up -d --wait db mailpit
uv sync --frozen --all-packages
bun install --frozen-lockfile
cd backend
uv run python manage.py migrate
uv run python manage.py create_initial_data
uv run python manage.py runserver
```

```powershell
# Second terminal, from the repository root
bun run dev
```

Open [the Vite development server](http://localhost:5173). It proxies Django requests to port 8000. For production SSR set `SITE_URL` to the primary HTTPS origin. Set `FRONTEND_HOST` for Django's email links and trusted origin. See [development](development.md) and [deployment](deployment-docker-compose.md) for configuration and the proxy trust boundary.

## Create a project from the template

To enable GitHub template generation, a repository administrator selects **Settings → General → Template repository**. From the repository home, choose **Use this template → Create a new repository**, leave **Include all branches** unchecked and clone the new repository. GitHub copies the default branch into a new history. Future starter fixes are ported explicitly. [GitHub's template guide](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template)

Initialize a fresh checkout before running setup-env. Choose one of the following entry points. The Python entry point also works when local PowerShell script execution is restricted.

```powershell
.\scripts\init-project.ps1 "Studio North" --slug studio-north --kind demo
```

```bash
bash scripts/init-project.sh "Studio North" --slug studio-north --kind demo
# Alternatively, on either platform:
python scripts/init-project.py "Studio North" --slug studio-north --kind demo
```

| Option | Effect |
| --- | --- |
| `--kind website\|app\|demo` | Records the project type. A demo enables the example route by default. |
| `--slug` | Sets the package name. The default derives from the display name. |
| `--description` | Sets the homepage description used in the initial HTML and social cards. |
| `--public-origin` | Records the generated site's primary HTTPS origin, for example `https://studio.example.com`. An explicit server-side `SITE_URL` takes precedence. |
| `--with-backend` | Keeps the included Django-backed application. Requesting a frontend-only configuration stops before writing files because the existing dashboard and authentication require the API. |
| `--with-seo`, `--no-seo` | Controls public indexing. SEO is on by default. |
| `--demo-integration`, `--no-demo-integration` | Enables or disables the sample demo and its public link. |
| `--with-gsap`, `--with-r3f` | Adds the selected pinned packages to the frontend manifest and resolves its Bun lock. Requires Bun and registry access. Add effects in a route only when needed. |
| `--install` | Installs locked dependencies, starts local PostgreSQL/Mailpit, migrates, creates the initial account and runs Django checks. Default and `--no-install` configure files only. |
| `--template-copy` | Explicitly allows a clean clone with the starter as its origin to be initialized. Use on a disposable or new project copy. |

Review the generated `frontend/src/project.json`, package manifests, `.env.example`, project title and preview artwork. The initializer prints which checks ran. If dependency installation is interrupted, use the native startup commands above to resume. Git remotes, license notices and commit history are preserved. Template maintainers work on branches, run the tests and record upstream provenance in [UPSTREAM.md](UPSTREAM.md).

## Public demos and agents

The sample at `/architecture` demonstrates SSR social previews and is excluded from indexing by default. Its manifest, domain requirements, custom-domain strategy and assets are described in [Demo integration](docs/demo-integration.md). The starter and a future Demo Hub have separate release cycles.

Read [AGENTS.md](AGENTS.md) for the repository map, [the skill catalog](agent-skills/README.md) for optional sources, and [skill selection](docs/skill-selection.md) for design, motion and browser verification.

## Verification

Quality checks run locally. This revision ships with the GitHub Actions workflows and Dependabot version-update schedule archived. The definitions and restoration instructions are in [optional automation](docs/optional-automation/README.md).

```powershell
python scripts/check-secrets.py
python -m unittest discover -s scripts/tests -v
bun scripts/agent-skills.mjs
bun run --cwd frontend biome check .
bun run --cwd frontend build
cd backend
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
uv run pytest
```

For Playwright, run the native app and Mailpit, install Chromium with `bun run --cwd frontend playwright install chromium`, then run `bun run --cwd frontend playwright test`. The full suite creates users and items in the configured development database. See [the implementation report](IMPLEMENTATION_REPORT.md) for the tested runtime and results.

### Troubleshooting local startup

- **Frontend exits during Docker startup.** Run `docker compose ps -a` and `docker compose logs --tail=100 frontend`. If the stack trace mentions `react-dom/server.bun` and a CommonJS wrapper, rebuild with `docker compose build frontend` and recreate it with `docker compose up -d --wait proxy`. The fixed image builds with Bun and serves SSR with Node 22.
- **Missing environment variables or a rejected login.** Run `python scripts/setup-env.py` from the repository root. It preserves an existing ignored `.env`. PostgreSQL and Django keep passwords in persistent storage. When reusing a database, use the matching local credentials or reset the account with Django's `changepassword` command.
- **Docker cannot contact its Linux engine.** Check `docker info` and start Docker Desktop in Linux-container mode. Native Django can also use an existing PostgreSQL service.
- **PowerShell blocks a script or the path contains spaces.** Use `Set-Location -LiteralPath 'C:\My Projects\Studio North'`, then `python scripts/init-project.py 'Studio North' --kind website`. Git Bash users can run `bash scripts/init-project.sh 'Studio North' --kind website`.

### The Items Example

`backend/app/items` is the reference implementation of the full pattern: model → migration → Ninja schemas → router → tests → frontend page. Copy it for new resources.

To remove it:

- Backend: delete `backend/app/items`, its entry in `INSTALLED_APPS` (`backend/app/settings.py`) and its router in `backend/app/api.py`; delete `backend/tests/api/routes/test_items.py` and `backend/tests/utils/item.py`; drop `/items` from `backend/tests/test_urls.py`.
- Client: `bash scripts/generate-client.sh`.
- Frontend: delete `frontend/src/routes/_layout/items.tsx` and `frontend/src/components/Items`, remove the Items entry from `frontend/src/components/Sidebar/AppSidebar.tsx`, delete `frontend/tests/items.spec.ts`. `frontend/src/routeTree.gen.ts` is regenerated on the next `bun run dev` or `bun run build`.

## API Contract Rules

The frontend client in `frontend/src/client` is generated from the backend's OpenAPI schema. To keep it predictable:

- **Router tag → Service name.** `Router(tags=["users"])` becomes `UsersService`.
- **View function name → SDK method name.** `def read_user_me(...)` in the `users` router becomes `UsersService.readUserMe` (operation id `users-read_user_me`).
- **Schema class name → TypeScript type name.** Use plain `ninja.Schema` classes with explicit names (`UserPublic`, `ItemsPublic`), not `ModelSchema`.
- **Errors** are `{"detail": "message"}` (`raise HttpError(400, "message")`), validation errors are `422` `{"detail": [{"loc", "msg", "type"}]}`.
- **Lists** take `skip` / `limit` query parameters and return `{"data": [...], "count": n}`.
- **Regenerate the client after each API change.** Run `bash scripts/generate-client.sh`, inspect `git diff -- frontend/src/client`, and include the generated changes with the backend change.

`backend/app/core/openapi.py` adapts Ninja's schema to the conventions above (operation ids, `OAuth2PasswordBearer` security scheme, `422` responses, `Body_*` form bodies).

## Backend Development

Backend docs: [backend/README.md](./backend/README.md).

## Frontend Development

Frontend docs: [frontend/README.md](./frontend/README.md).

## Deployment

Self-hosted deployment with Docker Compose: [deployment-docker-compose.md](./deployment-docker-compose.md).

## Development

General development docs: [development.md](./development.md).

This includes the local Django and Vite workflow, Docker Compose services, `.env` configuration, and more.

## License

Licensed under the terms of the MIT license. Based on the Full Stack FastAPI Template by Sebastián Ramírez, also MIT licensed.
