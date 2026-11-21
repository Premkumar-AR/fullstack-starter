# Contributing

This repository is the standard template for new projects. Changes here flow into every project created from it afterwards, so keep it minimal and general.

## Guidelines

- **Project-specific features stay in projects.** SSO, Celery, S3 storage, history tracking and similar belong in the projects that need them, not in the template.
- **Keep the API contract.** Follow the API Contract Rules in the [README](./README.md) and regenerate the frontend client after API changes (`bash scripts/generate-client.sh`).
- **Tests and coverage.** Cover backend changes with local tests. Run `uv run coverage report --fail-under=90` after coverage collection. UI changes need Playwright coverage in `frontend/tests`.
- **Dependencies.** Prefer the standard library, Django and the existing dependencies. Explain any new dependency in the pull request.

## Development Setup

See [development.md](./development.md). Local hooks are optional. Review the pinned tools and commands in `.pre-commit-config.yaml` before opting in.

```bash
uv run prek install
```

## Pull Requests

- Keep each pull request focused on one change.
- Include the commands and results from the local checks that exercise the change. For API changes, regenerate the TypeScript client and inspect the diff.
