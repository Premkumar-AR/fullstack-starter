"""Create a development environment file without displaying credentials."""

import os
import secrets
import sys
from pathlib import Path


def create_env(root: Path) -> None:
    template = (root / ".env.example").read_text(encoding="utf-8")
    replacements = {
        "SECRET_KEY": secrets.token_urlsafe(48),
        "FIRST_SUPERUSER_PASSWORD": secrets.token_urlsafe(24),
        "POSTGRES_PASSWORD": secrets.token_urlsafe(24),
    }
    lines = []
    for line in template.splitlines():
        name, _, _ = line.partition("=")
        lines.append(
            f"{name}={replacements.pop(name)}" if name in replacements else line
        )
    if replacements:
        raise ValueError("Missing credential fields in .env.example")
    path = root / ".env"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        print("Using the existing local .env.")
        return
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines) + "\n")
    print("Created .env with unique local development credentials.")


if __name__ == "__main__":
    try:
        create_env(Path(__file__).resolve().parents[1])
    except (OSError, ValueError) as error:
        sys.exit(str(error))
