# Working on the starter

Keep the public pages server-rendered. Root routes and metadata live in `frontend/src/routes` and the shared site configuration in `frontend/src/lib`. Django Ninja owns the API and Django admin. Follow `backend/app/items` for an example resource and preserve authentication checks in both the API and the dashboard. Update the backend schema first, then regenerate the TypeScript client with `bash scripts/generate-client.sh`.

The local and production gateways route `/api` and `/django-admin` to Django. Keep credentials in an ignored local env file or the deployment's secret store. Set the canonical origin and allowed hosts explicitly. Enforce private access in the application, even for pages excluded from search. Deployment requires an explicit request.

## Choosing UI guidance

Start a new visual identity with the pinned Taste guide and a brief covering the audience, content and primary action. For an existing UI, start with Impeccable's critique. Read GSAP guidance for a timeline, or React Three Fiber guidance for a spatial interaction. Supply reduced-motion or static alternatives and verify the rendered result in a real browser. Backend work uses the existing Django tools.

For design work, select the applicable phase in [the decision matrix](docs/skill-selection.md). Look up the entry in [the registry](agent-skills/registry.yaml) and read only the skill instructions relevant to the current task. Codex can invoke `$select-ui-skill`. Other agents can follow the same matrix directly.

Start with the audience, the real content and the action the page supports. Choose one visual direction. Use licensed assets and label illustrative material honestly. Preserve semantic headings, focus order, contrast and a usable reduced-motion experience. Verify rendered pages on small and large screens. Keep third-party hooks disabled and use the current agent's ordinary permission boundaries.

## Verification

Run checks locally and record the commands and outcomes with the change. The template archives GitHub workflows and scheduled dependency updates in [optional automation](docs/optional-automation/README.md). Repository settings and reactivation require an explicit decision. For parallel agent work, assign distinct files, integrate once, and verify the resulting checkout.

Configure the local environment before running the commands below. [Setup instructions](README.md)

| Directory | Command | Coverage |
| --- | --- | --- |
| Root | `uv sync --frozen` and `bun install --frozen-lockfile` | Locked workspaces |
| `backend` | `uv run python manage.py check` and `uv run python manage.py makemigrations --check --dry-run` | Settings and migrations |
| `backend` | `uv run pytest` | API, auth and persisted data with PostgreSQL |
| `backend` | `uv run bash scripts/lint.sh` | mypy, Ruff lint and format |
| `frontend` | `bunx biome check .` and `bun run build` | Read-only lint, typecheck, SSR build |
| Root | `docker compose run --rm playwright` | Existing browser suite against the stack |
| Root | `bun scripts/agent-skills.mjs` | Registry validation and project-local skill inventory |

The generated API client, route tree and migration files must agree with their source. Use test accounts for browser recordings and inspect screenshots before making visual claims.
