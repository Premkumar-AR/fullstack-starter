# DeepSense Fullstack Starter

A Django Ninja API, PostgreSQL and a TanStack Start React frontend for new projects and public demos. The same NGINX gateway serves the React application at `/`, the API at `/api/v1/` and Django admin at `/django-admin/`. The authenticated dashboard uses the generated TypeScript client. Argon2 passwords, JWT login, password recovery, React Email, Mailpit, Django admin and the upstream tests are included.

## Run the starter on Windows

Install Git, Python 3.9+ for the setup scripts, uv, Bun and Docker Desktop with its Linux engine running. The backend uses Python 3.14 (uv can provision it). CI uses Bun 1.3.12. For a native frontend build use a Node version supported by the locked Vite version (22.12+ or 24 LTS). Run the following in PowerShell from the repository root.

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

Start only PostgreSQL and Mailpit with Compose, then use two terminals. If switching from the full Compose stack, stop it first to free the ports.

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

A repository administrator can enable **Template repository** in GitHub settings. Choose **Use this template → Create a new repository**, then clone the new repository. GitHub copies the selected template content into a new history. Future starter fixes are ported explicitly. See [GitHub's template guide](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template).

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

```powershell
python -m unittest discover -s scripts/tests
bun run --cwd frontend build
cd backend
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
uv run pytest
```

For Playwright, run the native app and Mailpit, install Chromium with `bun run --cwd frontend playwright install chromium`, then run `bun run --cwd frontend playwright test`. The full suite creates users and items in the configured development database. See [the implementation report](IMPLEMENTATION_REPORT.md) for the tested runtime and results.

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
- **Regenerate the client after every API change**: `bash scripts/generate-client.sh`. The *Check Frontend Client* workflow fails if you forget.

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
