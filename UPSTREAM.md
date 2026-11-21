# Upstream foundation

DeepSense imported the MIT-licensed [ashokdath/fullstack-starter](https://github.com/ashokdath/fullstack-starter) on 2026-11-21. The source snapshot is [3248247ed17137c687e16ffdf1d48462d1f3530f](https://github.com/ashokdath/fullstack-starter/commit/3248247ed17137c687e16ffdf1d48462d1f3530f). The original copyright notices and terms are in [LICENSE](LICENSE).

The import starts a new history at a source snapshot. It excludes upstream's `.env` and `frontend/.env`. The root file held development placeholders for `SECRET_KEY`, `FIRST_SUPERUSER_PASSWORD` and `POSTGRES_PASSWORD`; `DATABASE_URL` referenced the database password. The frontend file contained local service URLs. The source-tree review found no live-looking keys or tokens in the inspected snapshot. Any operator who reused an upstream placeholder should replace the signing key and reset the actual database and administrator credentials. Updating environment variables alone does not reset the credentials of existing users or database volumes. Older copies of the upstream files remain in the original project's public history.

## Bringing in a later change

Review the upstream comparison from the recorded commit to a chosen release or commit, including changed environment files, hooks, dependency locks and workflows. Apply relevant source changes on a fresh feature branch in this project. Retain license notices, update this provenance record, regenerate the API client for schema changes and run the backend, frontend and Compose tests before merging.
