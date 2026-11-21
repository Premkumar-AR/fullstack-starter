"""Check the Git index for local environment files, private keys and known token formats."""

import os
import subprocess
import sys
from pathlib import PurePosixPath

TOKEN_PATTERN = (
    r"-----BEGIN ([A-Z0-9]+ )*PRIVATE KEY-----"
    r"|(github_pat_|gh[pousr]_|sk_live_)[A-Za-z0-9_]{16,}"
    r"|(AKIA|ASIA)[A-Z0-9]{16}"
)


def main() -> int:
    names = subprocess.check_output(["git", "ls-files", "--cached", "-z"])
    flagged = set()
    for name in filter(None, names.split(b"\0")):
        path = os.fsdecode(name)
        leaf = PurePosixPath(path).name.lower()
        if leaf == ".env" or (leaf.startswith(".env.") and leaf != ".env.example"):
            flagged.add(path)
    hits = subprocess.run(
        ["git", "grep", "--cached", "-I", "-l", "-z", "-E", "-e", TOKEN_PATTERN, "--"],
        stdout=subprocess.PIPE,
        check=False,
    )
    if hits.returncode not in (0, 1):
        return hits.returncode
    flagged.update(os.fsdecode(p) for p in hits.stdout.split(b"\0") if p)
    if flagged:
        for path in sorted(flagged):
            print(f"Review staged file: {path}", file=sys.stderr)
        return 1
    print("Tracked-file credential check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
