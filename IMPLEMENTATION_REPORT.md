# Finalization and local verification

Verified on Windows on 21 November 2026. The starting GitHub revision was `aae59e75e4b768e89afde9607e6fb7320f6c92ae`. The delivery branch is [feat/deepsense-starter-foundation](https://github.com/Premkumar-AR/fullstack-starter/tree/feat/deepsense-starter-foundation).

## What changed

- Archived all nine Actions workflows and the Dependabot version-update schedule byte for byte. Each file can be restored independently. [Archive and restoration instructions](docs/optional-automation/README.md)
- Fixed the container crash in React server rendering. The image installs and builds with pinned Bun and runs the production server and its health probe under Node 22. [Frontend Dockerfile](frontend/Dockerfile)
- Gave both Docker backend test entry points separate databases, credentials, project names and coverage directories per invocation. Concurrent runs and a failing invocation were checked for cleanup. [Test entry point](scripts/test.sh)
- Added project-specific homepage descriptions and public origins across SSR titles, cards and canonicals. Generated projects inherit the selected name in their branding. Git Bash skips a broken Windows Python launcher. [Project creation](README.md#create-a-project-from-the-template)
- Replaced the plaintext password in admin-created account emails with the existing password recovery flow. The API test examines the rendered welcome message. Two browser tests now await successful recovery submission before polling Mailpit.
- Recorded explicit names for all seven skill references and clarified selection, licensing and optional installation. The registry and the two project-local Codex skills can also be read manually. [Selection guide](docs/skill-selection.md)

## Local gates

| Status | Check | Observed result |
| --- | --- | --- |
| PASS | Dependencies and native services | Fresh Windows checkout. uv 0.12.4, Python 3.14.7, Django 6.1.2, Node 22.22.3. Bun 1.3.3 installed the locked dependencies and pinned 1.3.12 repeated the frozen install and production build. Host-native Django, Vite, srvx and NGINX 1.29.3 used disposable PostgreSQL 18.6 and Mailpit 1.33.1 containers. |
| PASS | Django | Migrations applied, no pending model changes, system check and initial data succeeded. **107 passed**, **99%** statement coverage, 7 of 751 statements missed. Ruff and mypy passed. The rendered welcome email contained the recovery link and excluded the supplied password. |
| PASS | Frontend and API contract | Full TypeScript project check, Biome and production build passed. Regenerating the client from Django's development schema produced no diff. React Email exported the checked-in welcome HTML. |
| PASS | Full browser suite | **75 passed**, two workers, zero retries, 59.4 seconds. Covered login, signup, dashboard, admin user management, items, settings, real SMTP recovery and public SSR through the gateway. |
| PASS | HTTP and SEO | Raw HTTP and public Playwright checks covered metadata, canonical, robots, sitemap, dashboard noindex, and the two distinct unauthenticated 1200 × 630 PNGs. NGINX served the previews as image/png with a one-hour public cache. Forged forwarding headers did not change configured canonical URLs. Viewports checked at 390, 820, 1024 and 1440 pixels. |
| PASS | Initializer | **5 Windows tests**, including PowerShell, Git Bash launcher fallback, invalid inputs, existing project protection and preserved Git state. Two independently generated projects built and served; details below. |
| PASS | Skill discovery | Catalog validation succeeded, seven pinned links returned HTTP 200, and a fresh Codex app-server skills listing found `library-skills` and `select-ui-skill`. R3F skill material remains link-only pending licensing clarification. React Bits has redistribution restrictions. |
| PASS | Docker | Linux engine 28.0.4, Compose 2.34.0. Local development and deployment configurations each produced four healthy services. The latter used Gunicorn, Node 22.23.4, PostgreSQL and NGINX on loopback. Its additional public Chromium run passed **8/8**. |
| PASS | Credentials and provenance | The Git index passed the repository credential check, and an isolated staged synthetic token was rejected. Reviewed this repository's branch history for tracked environment files and supported token patterns. Only the two example env files are tracked. License and provenance match the starting revision. [Upstream record](UPSTREAM.md) |
| SKIPPED | Live deployment and social-platform caches | HTTPS canonical values were asserted using local servers. No production domain, TLS edge or external sharing-platform cache was exercised. |

## Reproducing the native checks

From the repository root, using a disposable environment and database:

```powershell
python scripts/setup-env.py
uv sync --frozen --all-packages
bun install --frozen-lockfile
python -m unittest discover -s scripts/tests -v
python scripts/check-secrets.py
bun scripts/agent-skills.mjs --verify-links
bun run email:export
```

From `backend`, with the synced virtual environment active:

```powershell
python manage.py migrate
python manage.py create_initial_data
python manage.py collectstatic --noinput
python manage.py check
python manage.py makemigrations --check --dry-run
ruff check app tests
ruff format --check app tests
python -m mypy app
coverage run -m pytest -q --tb=line
coverage report --fail-under=90
python manage.py export_openapi_schema --api app.api.api --output ../frontend/openapi.json
python manage.py runserver 127.0.0.1:18077 --noreload
```

From `frontend`:

```powershell
bun run generate-client
git diff --quiet -- src/client
..\node_modules\.bin\biome.exe check . --no-errors-on-unmatched --files-ignore-unknown=true
..\node_modules\.bin\tsc.exe -p tsconfig.json
bun run build
bun run start
```

The SSR server used `HOST=127.0.0.1`, `PORT=15177`, `NODE_ENV=production`, `SITE_URL=http://127.0.0.1:15176` and `API_INTERNAL_URL=http://127.0.0.1:18077`. Native NGINX used the repository routing with loopback upstreams and the collected static root substituted. Its test and startup commands were `nginx.exe -t -c conf/verify.conf` and `nginx.exe -c conf/verify.conf`. A separate Vite smoke used `..\node_modules\.bin\vite.exe dev --host 127.0.0.1 --port 15178 --strictPort` and checked the home, demo, API, admin and CSS.

From `frontend`, the integration suite used the repository's Playwright executable:

```powershell
$env:PLAYWRIGHT_BASE_URL = 'http://127.0.0.1:15176'
$env:SITE_URL = 'http://127.0.0.1:15176'
$env:API_INTERNAL_URL = 'http://127.0.0.1:18077'
$env:MAILPIT_HOST = 'http://127.0.0.1:18076'
bun run playwright test --workers=2 --reporter=line
```

The first full run passed 73/75. The recovery tests began their five-second inbox poll while the API was still handling the request. Each now awaits the matching HTTP 200 and success message before inspecting the delivered email. One targeted run during replacement of frontend artifacts failed at setup. The full suite passed after both services restarted on the integrated revision.

## Independent project checks

Two clean checkouts lived temporarily under `C:\Users\prem\Documents\ChatGPT\Fullstack starter\qa-generated`. Each used its own Git history, origin, generated credentials and database. The initializers preserved unrelated files, Git history and remotes. Each checkout had an ignored local env, nine archived workflows and zero active workflows.

```powershell
.\scripts\init-project.ps1 'Northline Field Notes' --kind website --description 'Field reports and drawings from the Northline studio.' --public-origin https://northline.example --no-seo
```

```bash
bash scripts/init-project.sh 'DeepSense Sample Studio' --kind demo --description 'Explore drawings and models from DeepSense Sample Studio.' --public-origin https://studio.example --with-seo
```

For each project, ran `bun install --frozen-lockfile`, `uv sync --frozen --all-packages`, and `bun run --cwd frontend build`. In the synced backend environment, ran `python manage.py migrate --noinput`, `python manage.py create_initial_data`, `python manage.py check`, `python manage.py makemigrations --check --dry-run`, and `python -m pytest -q --tb=line`. Against each production SSR process, ran `playwright test --project=public --workers=2 --reporter=line` plus independent requests to the initial HTML and preview PNG.

| Project | Actual HTTP origin | Result |
| --- | --- | --- |
| Northline Field Notes | `http://127.0.0.1:18242` | 107 backend and 8 public browser tests passed. The homepage had its custom description and canonical, requested noindex, and supplied an empty sitemap. The demo returned 404. |
| DeepSense Sample Studio | `http://127.0.0.1:18243` | 107 backend and 8 public browser tests passed. The homepage was indexable, and the sample demo supplied its own social card and noindex directive. |

A third disposable checkout, **Motion Opt In**, resolved `--with-gsap --with-r3f` and passed a frozen lockfile check. The ordinary projects excluded these packages. All three checkouts were removed after verification. Their reserved HTTPS origins were configuration values used for local tests.

## Docker reproduction and repair

Both historical GitHub runs reported the frontend exiting with code 1. Running the original image locally exposed the exception from React DOM's Bun server module: `TypeError: Expected CommonJS module to have a function wrapper`. PID 1 exited when srvx launched with Bun 1.3.12. The repaired image builds with the same frozen Bun lock and serves with Node 22.23.4. The health check also runs under Node. [Historical Docker run](https://github.com/Premkumar-AR/fullstack-starter/actions/runs/44903407466) · [Historical Playwright run](https://github.com/Premkumar-AR/fullstack-starter/actions/runs/44903407431)

The checks used a disposable Compose project, a generated env file and loopback ports. The development-only port override moved the gateway to 39281 and removed unused published ports. The deployment fixture used `DOMAIN=studio.example.test` and `APP_PORT=39282`. From the root, these were the Compose arguments and commands:

```powershell
$base = @('--env-file','../docker-check-final/.env','-p','ds-final-docker','-f','compose.yml')
$dev = $base + @('-f','compose.override.yml','-f','../docker-check-final/dev-ports.yml')
$prod = $base + @('-f','compose.deploy.yml')
docker compose @base build frontend backend
# Run each mode separately, with its matching environment.
foreach ($mode in 'dev','prod') {
    $files = if ($mode -eq 'dev') { $dev } else { $prod }
    docker compose @files config --quiet
    docker compose @files run --rm backend bash scripts/prestart.sh
    docker compose @files up --no-build -d --wait --wait-timeout 180 proxy
    docker compose @files ps
    docker compose @files logs --tail 8 frontend
    # Exercise the HTTP checks below while this mode is running.
    docker compose @files down
}
```

Both gateways returned successful responses for `/`, `/architecture`, `/og/starter.png`, `/og/courtyard.png`, `/sitemap.xml`, `/robots.txt`, `/api/v1/utils/health-check/`, `/django-admin/login/` and `/static/admin/css/base.css`. The login endpoint issued a token that authorized `/api/v1/users/me`. The production test checked zero frontend restarts. From `frontend`, `node ../node_modules/@playwright/test/cli.js test --project=public --workers=2 --reporter=line` passed with the deployment gateway as `PLAYWRIGHT_BASE_URL` and the test HTTPS canonical as `SITE_URL`.

Docker's direct GHCR token request for the pinned uv image returned HTTP 403 on this machine. Host HTTPS could reach the official registry. The test fetched the pinned Linux/amd64 manifest and checked each layer digest before importing it locally. Its manifest digest was `sha256:08a7428e3daeb4ff634fe06d3d9aec278579e88f770b5d141e5a408cb998f40a`. The ordinary backend Dockerfile built against that exact image.

`bash scripts/test.sh` passed **107 tests with 99% coverage**. A concurrent `bash scripts/test-local.sh -k 'test_openapi or test_health_check'` passed five selected tests. Each retained its own HTML coverage report. `bash scripts/test.sh --invalid-test-option` returned pytest's exit code 4. Inspection confirmed that all three runs removed their own containers, volumes and networks, while the separate deployment gateway remained healthy.

## Repository and deployment boundaries

The private repository had eight open Dependabot pull requests, the feature branch as its default and no `main` branch. The archive removes all checked-in automation entry points from the delivery branch. Repository-level security update settings are independent. A maintainer can create `main` at the accepted commit and then select it in GitHub settings if a different default is desired. [Automation archive](docs/optional-automation/README.md)

For a public deployment, configure the HTTPS origin, allowed hosts, trusted TLS proxy and fresh credentials, and verify the public preview images from outside the network. Frontend access tokens use localStorage; mutually untrusted projects need separate origins. The sample manifest alone cannot claim a domain, mount another app, or protect private assets. [Deployment guide](deployment-docker-compose.md) · [Demo contract](docs/demo-integration.md)
