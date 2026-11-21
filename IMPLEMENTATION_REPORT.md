# Implementation and verification

Tested on Windows on 21 November 2026. The delivery branch is `feat/deepsense-starter-foundation` in [Premkumar-AR/fullstack-starter](https://github.com/Premkumar-AR/fullstack-starter/tree/feat/deepsense-starter-foundation).

## What changed

- Imported upstream `3248247` into a clean MIT-licensed snapshot. The target repository had no branches. The two upstream environment files were excluded from the new history. The upstream system check passed and pytest collected 90 original tests under Python 3.14. [Import provenance and credential review](UPSTREAM.md)
- Preserved the Django Ninja API, generated TypeScript client, PostgreSQL, authentication, password resets, admin, React Email, dashboard and upstream CI. Added validated hosts and origins, explicit proxy trust, generated local credentials and NGINX admin static-file support. Fixed a Windows encoding error that caused account creation and password recovery emails to fail.
- Added the server-rendered Courtyard Study at `/architecture`, a validated demo manifest, two original public preview images and a canonical-origin contract. The sample is publicly viewable with `noindex,follow`. [Demo and sharing guide](docs/demo-integration.md)
- Added PowerShell and Bash entry points with a shared initializer, preserved remotes and attribution, and added opt-in motion packages. Published seven pinned design and engineering resources with discovery and installation guidance. [Setup instructions](README.md) · [Skill registry](agent-skills/registry.yaml)

## Test results

Windows native checks used Python 3.14.7, Django 6.1.2, Node 22.22.3, Bun 1.3.3, PostgreSQL 18 and Chromium from the locked Playwright 1.63.0 dependency. Docker builds and CI use Bun 1.3.12. The integration run used an isolated loopback database and Mailpit 1.34.0.

| Status | Check | Evidence |
| --- | --- | --- |
| PASS | Locked installs | `uv sync --frozen --all-packages` and `bun install --frozen-lockfile` completed on Windows. |
| PASS | Backend | `python manage.py migrate`, `create_initial_data`, `check` and `makemigrations --check --dry-run` succeeded. `coverage run -m pytest -q` passed **107 tests**, with **99%** total statement coverage. |
| PASS | Backend quality | `ruff check app tests`, `ruff format --check app tests`, `mypy app` succeeded. |
| PASS | Generated API client | Exported the development Django Ninja schema and ran `bun run generate-client` in `frontend`. Git found no differences under `frontend/src/client`. |
| PASS | Frontend | In `frontend`, `bun run build`, full TypeScript project checking and read-only Biome checks passed. |
| PASS | End-to-end suite | `playwright test --workers=2 --reporter=line` passed **75 tests** against the production frontend, NGINX, Django, PostgreSQL and Mailpit. Coverage includes login, signup, admin user management, dashboard, items, settings, emailed password reset and public SSR. |
| PASS | HTTP and gateway | Native NGINX 1.29.3 loaded the repository gateway routes with loopback test ports and native service addresses. Home, demo, API health, Django admin login, admin CSS, sitemap, robots and social PNG returned 200. The gateway returned `image/png` and `Cache-Control: public, max-age=3600` for the demo image. |
| PASS | Metadata and responsive rendering | The public Playwright project checked initial HTML, canonical origin, social cards, PNG dimensions, XML and noindex behavior. Inspected the home and demo pages at 390, 820, 1024 and 1440 pixels with keyboard interaction and overflow checks. [Browser screenshots](docs/verification/public-pages.png) |
| PASS | Alternate project | Built an isolated rebranded frontend with SEO and demo integration disabled. Its homepage used the selected name and noindex, its sitemap was empty, its demo returned 404 and all 8 public tests passed. |
| PASS | Initializer | `python -m unittest discover -s scripts/tests -v` passed 4 tests on Windows, including the real PowerShell wrapper, protection of existing work, and preserving Git state. An additional disposable demo with `--with-gsap --with-r3f` resolved both packages and passed a frozen lockfile check. |
| PASS | Skill discovery | `bun scripts/agent-skills.mjs --verify-links` validated 7 pinned sources. Codex discovery listed both local skills with all optional third-party skills absent. |
| PASS | Configuration and credentials | Both development and deployment `docker compose config --quiet` checks passed. `python scripts/check-secrets.py` passed on the index and rejected a synthetic credential fixture. Application tests cover invalid origins, production placeholder rejection and proxy trust. |
| BLOCKED | Local Docker image build and container execution | Docker Desktop timed out starting its Linux engine. The database, mail server, NGINX and production frontend were exercised as native processes. The Linux Compose and browser workflows are configured for the delivery branch. |
| SKIPPED | Live deployment and social platform caches | Verification used local HTTP endpoints. No public hostname, TLS certificate or social-platform credentials were provisioned. |

## Operational limits

The delivery contains the feature branch only. Selecting the first branch in an empty repository gives GitHub a branch to show by default. Enabling GitHub's **Template repository** setting is a separate repository administration decision.

Production needs a configured HTTPS origin, a trusted TLS edge, unique secrets and verified hostnames. Django's deployment check reports the HSTS and SSL-redirect warnings W004 and W008 when the outer proxy owns those policies. Browser JWTs remain in localStorage, so separate origins are appropriate for mutually untrusted projects. Check the deployed canonical and preview image from outside the network when configuring a real domain.
