#!/usr/bin/env sh
# Run the Django suite against a fresh, private Compose database.
set -eu
cd "$(dirname "$0")/.."

for python_cmd in python3 python; do
  if "$python_cmd" -c 'import secrets' >/dev/null 2>&1; then break; fi
done
random_hex() { "$python_cmd" -c 'import secrets, sys; print(secrets.token_hex(int(sys.argv[1])))' "$1"; }

project="ds-test-$(random_hex 16)"
SECRET_KEY=$(random_hex 48)
POSTGRES_PASSWORD=$(random_hex 24)
FIRST_SUPERUSER_PASSWORD=$(random_hex 24)
export SECRET_KEY POSTGRES_PASSWORD FIRST_SUPERUSER_PASSWORD
export FIRST_SUPERUSER='admin@example.com' PROJECT_NAME='Starter test'
export COMPOSE_PROJECT_NAME="$project"

compose() {
  docker compose --env-file .env.example -p "$project" -f compose.yml -f compose.test.yml "$@"
}
cleanup() {
  status=$?
  trap - EXIT
  compose down --volumes --rmi local || status=1
  exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "Compose test project: $project"
mkdir -p "backend/htmlcov/$project"
compose build backend
compose up -d --wait db
compose run -T --rm --no-deps backend-tests bash scripts/tests-start.sh "$@"
echo "Coverage report: backend/htmlcov/$project/index.html"
