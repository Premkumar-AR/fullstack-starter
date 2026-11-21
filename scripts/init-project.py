"""Configure a fresh copy of the starter. Invoked by both platform wrappers."""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BRAND = Path("frontend/src/project.json")
TEMPLATE = "fullstack-starter"


def https_origin(value):
    """Accept a public DNS origin; local HTTP testing uses the SITE_URL override."""
    parsed = urlsplit(value)
    host = parsed.hostname or ""
    labels = host.split(".")
    if (
        parsed.scheme != "https"
        or not re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?/?", value)
        or len(host) > 253
        or not all(
            re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in labels
        )
        or parsed.port == 0
    ):
        raise argparse.ArgumentTypeError(
            "Use an HTTPS origin with a DNS hostname and optional port."
        )
    return f"https://{host}" + (
        f":{parsed.port}" if parsed.port not in (None, 443) else ""
    )


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Site, admin and email display name")
    parser.add_argument("--slug", help="Lowercase repository/package name")
    parser.add_argument(
        "--description", help="Public homepage and social preview description"
    )
    parser.add_argument(
        "--public-origin",
        type=https_origin,
        help="Default HTTPS origin for public metadata; SITE_URL overrides this at runtime",
    )
    parser.add_argument("--kind", choices=["website", "app", "demo"], default="app")
    parser.add_argument(
        "--with-backend",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Django is required by the included auth, admin and API",
    )
    parser.add_argument("--no-backend", dest="with_backend", action="store_false")
    parser.add_argument(
        "--with-seo", action=argparse.BooleanOptionalAction, default=True
    )
    parser.add_argument("--no-seo", dest="with_seo", action="store_false")
    parser.add_argument("--demo-integration", action=argparse.BooleanOptionalAction)
    parser.add_argument("--with-gsap", action="store_true")
    parser.add_argument("--with-r3f", action="store_true")
    install = parser.add_mutually_exclusive_group()
    install.add_argument(
        "--install",
        dest="install",
        action="store_true",
        help="Also install dependencies and prepare the local database",
    )
    install.add_argument("--no-install", dest="install", action="store_false")
    parser.set_defaults(install=False)
    parser.add_argument(
        "--template-copy",
        action="store_true",
        help="Allow initialization of a clone whose origin points at the starter",
    )
    # Compatibility with the upstream CLI. Both are now the default behavior.
    parser.add_argument(
        "--no-git", "--keep-script", action="store_true", help=argparse.SUPPRESS
    )
    options = parser.parse_args()
    options.name = options.name.strip()
    if not re.fullmatch(r"[\w][\w .&'()-]{0,79}", options.name):
        parser.error(
            "Use 1â€“80 letters, digits, spaces, dots, ampersands, parentheses, apostrophes or hyphens."
        )
    if options.slug is None:
        options.slug = re.sub(r"[^a-z0-9]+", "-", options.name.lower()).strip("-")
    if (
        not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", options.slug)
        or len(options.slug) > 80
    ):
        parser.error(
            "Provide --slug with up to 80 lowercase ASCII letters, digits and internal hyphens."
        )
    if not options.with_backend:
        parser.error(
            "The included authentication and dashboard require Django. Use --with-backend or omit this flag."
        )
    if options.description is not None:
        options.description = options.description.strip()
        if not options.description or not options.description.isprintable():
            parser.error("Provide a non-empty, single-line description.")
    if options.demo_integration is None:
        options.demo_integration = options.kind == "demo"
    return options


def command(name, *args, cwd=ROOT):
    program = shutil.which(name)
    if not program:
        raise ValueError(f"{name} is required for this option.")
    subprocess.run([program, *args], cwd=cwd, check=True)


def check_checkout(options):
    if (ROOT / ".git").exists():
        if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT).strip():
            raise ValueError(
                "Commit or move local changes before initializing this checkout."
            )
        origin = (
            subprocess.run(
                ["git", "remote", "get-url", "origin"],
                capture_output=True,
                check=False,
                text=True,
                cwd=ROOT,
            )
            .stdout.strip()
            .lower()
        )
        if not options.template_copy and re.search(
            r"github\.com[:/](premkumar-ar|ashokdath)/fullstack-starter(?:\.git)?/?$",
            origin,
        ):
            raise ValueError(
                "This checkout points at the starter. Use a fresh generated repo or pass --template-copy."
            )
    if (ROOT / ".env").exists():
        raise ValueError(
            "A local .env already exists. Initialize a fresh copy to preserve your settings."
        )
    tools = {"docker", "uv", "bun"} if options.install else set()
    if options.with_r3f or options.with_gsap:
        tools.add("bun")
    for tool in tools:
        if not shutil.which(tool):
            raise ValueError(f"Install {tool} before using the selected options.")


def json_text(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def prepare_files(options):
    def read(path):
        return (ROOT / path).read_text(encoding="utf-8")

    package = json.loads(read("package.json"))
    brand = json.loads(read(BRAND))
    if package["name"] != TEMPLATE or "kind" in brand:
        raise ValueError("This project has already been initialized.")
    package["name"] = options.slug
    brand.update(
        siteName=options.name,
        description=options.description
        or f"{options.name} website and account dashboard.",
        publicOrigin=options.public_origin,
        kind=options.kind,
        seo=options.with_seo,
        demoIntegration=options.demo_integration,
    )
    sample, count = re.subn(
        r"^PROJECT_NAME=.*$",
        f"PROJECT_NAME={options.name}",
        read(".env.example"),
        flags=re.MULTILINE,
    )
    if count != 1:
        raise ValueError("Expected one PROJECT_NAME in .env.example.")
    lock = read("bun.lock")
    root_name = f'"name": "{TEMPLATE}"'
    if root_name not in lock:
        raise ValueError(
            "Unexpected Bun workspace lock. Check the root name before initializing."
        )
    files = {
        Path("package.json"): json_text(package),
        BRAND: json_text(brand),
        Path(".env.example"): sample,
        Path("bun.lock"): lock.replace(root_name, f'"name": "{options.slug}"', 1),
        Path("README.md"): read("README.md").replace(
            "# DeepSense Fullstack Starter\n", f"# {options.name}\n", 1
        ),
    }
    if options.with_gsap or options.with_r3f:
        frontend = Path("frontend/package.json")
        deps = json.loads(read(frontend))
        if options.with_gsap:
            deps["dependencies"]["gsap"] = "3.13.0"
        if options.with_r3f:
            deps["dependencies"].update(
                {"@react-three/fiber": "9.4.0", "three": "0.180.0"}
            )
            deps["devDependencies"]["@types/three"] = "0.180.0"
        files[frontend] = json_text(deps)
        # Resolve the complete workspace in isolation, before touching the checkout.
        with tempfile.TemporaryDirectory() as folder:
            scratch = Path(folder)
            for path in [
                Path("package.json"),
                frontend,
                *[p.relative_to(ROOT) for p in ROOT.glob("packages/*/package.json")],
                Path("bun.lock"),
            ]:
                (scratch / path).parent.mkdir(parents=True, exist_ok=True)
                (scratch / path).write_text(
                    files.get(path, read(path)), encoding="utf-8"
                )
            command(
                "bun", "install", "--lockfile-only", "--ignore-scripts", cwd=scratch
            )
            files[Path("bun.lock")] = (scratch / "bun.lock").read_text(encoding="utf-8")
    return files


def apply_configuration(files):
    originals = {}
    try:
        for path, value in files.items():
            destination = ROOT / path
            originals[destination] = destination.read_bytes()
            destination.write_bytes(value.encode("utf-8"))
        subprocess.run(
            [sys.executable, ROOT / "scripts/setup-env.py"], cwd=ROOT, check=True
        )
    except BaseException:
        for destination, contents in originals.items():
            destination.write_bytes(contents)
        raise


def main():
    options = arguments()
    check_checkout(options)
    apply_configuration(prepare_files(options))
    print(
        f"PASS configuration: {options.name} ({options.slug}), {options.kind}, Django enabled."
    )
    print(
        f"SEO: {options.with_seo}. Demo integration: {options.demo_integration}. "
        f"GSAP: {options.with_gsap}. React Three Fiber: {options.with_r3f}."
    )
    if options.install:
        command("bun", "install", "--frozen-lockfile")
        command("uv", "sync", "--frozen", "--all-packages")
        command("docker", "compose", "up", "-d", "--wait", "db", "mailpit")
        for task in ["migrate", "create_initial_data", "check"]:
            command(
                "uv",
                "run",
                "--frozen",
                "python",
                "manage.py",
                task,
                cwd=ROOT / "backend",
            )
        print("PASS database migrations, initial account and Django system checks.")
    else:
        print(
            "SKIPPED dependency installation and database checks. See README for startup commands."
        )
    print(
        "Review the public metadata in frontend/src/project.json and both social preview images."
    )
    print(
        "Commit the generated project when ready. Local credentials are in the ignored .env."
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Initialization stopped: {error}")
