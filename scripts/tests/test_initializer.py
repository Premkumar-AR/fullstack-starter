"""Exercise the real initializer in isolated copies without installing services."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class InitializerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.copy = Path(directory.name)
        for name in (
            "package.json",
            "README.md",
            "bun.lock",
            ".env.example",
            ".gitignore",
            "frontend/src/project.json",
            "scripts/init-project.py",
            "scripts/setup-env.py",
            "scripts/init-project.ps1",
            "scripts/init-project.sh",
            "LICENSE",
        ):
            path = self.copy / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, path)
        # Exercise the fresh-template contract even inside a generated project.
        package_file = self.copy / "package.json"
        package = json.loads(package_file.read_text())
        lock_file = self.copy / "bun.lock"
        lock_file.write_text(
            lock_file.read_text().replace(
                f'"name": "{package["name"]}"', '"name": "fullstack-starter"', 1
            )
        )
        package["name"] = "fullstack-starter"
        package_file.write_text(json.dumps(package))
        brand_file = self.copy / "frontend/src/project.json"
        brand = json.loads(brand_file.read_text())
        brand.pop("kind", None)
        brand_file.write_text(json.dumps(brand))

    def run_init(self, *args):
        return subprocess.run(
            [sys.executable, "scripts/init-project.py", *args],
            cwd=self.copy,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_demo_and_private_env(self):
        original_license = (self.copy / "LICENSE").read_bytes()
        result = self.run_init(
            "Studio North", "--kind", "demo", "--no-seo", "--no-install"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        project = json.loads((self.copy / "frontend/src/project.json").read_text())
        self.assertEqual(project["siteName"], "Studio North")
        self.assertTrue(project["demoIntegration"])
        self.assertFalse(project["seo"])
        self.assertEqual(
            json.loads((self.copy / "package.json").read_text())["name"], "studio-north"
        )
        env = (self.copy / ".env").read_text()
        self.assertIn("PROJECT_NAME=Studio North", env)
        for line in env.splitlines():
            if line.startswith(
                ("SECRET_KEY=", "POSTGRES_PASSWORD=", "FIRST_SUPERUSER_PASSWORD=")
            ):
                self.assertNotIn("example-only", line)
                self.assertNotIn(line.partition("=")[2], result.stdout + result.stderr)
        self.assertEqual(original_license, (self.copy / "LICENSE").read_bytes())
        self.assertNotEqual(self.run_init("Rewrite").returncode, 0)
        self.assertEqual((self.copy / ".env").read_text(), env)

    def test_rejects_invalid_options_before_writing(self):
        for args in (
            ("Name", "--slug", "../other"),
            ("Name", "--no-backend"),
            ("a\nkey=value",),
        ):
            with self.subTest(args=args):
                self.assertNotEqual(self.run_init(*args).returncode, 0)
                self.assertFalse((self.copy / ".env").exists())
                self.assertEqual(
                    json.loads((self.copy / "package.json").read_text())["name"],
                    "fullstack-starter",
                )

    def test_git_preserves_remote_and_dirty_work(self):
        def git(*args):
            return subprocess.check_output(
                ["git", *args], cwd=self.copy, text=True
            ).strip()

        git("init", "-q")
        git("remote", "add", "origin", "https://example.com/studio.git")
        self.assertNotEqual(self.run_init("Studio").returncode, 0)
        git("add", ".")
        git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "-qm",
            "fixture",
        )
        before = git("rev-parse", "HEAD")
        result = self.run_init("Studio")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(git("rev-parse", "HEAD"), before)
        self.assertEqual(
            git("remote", "get-url", "origin"), "https://example.com/studio.git"
        )
        self.assertEqual(git("check-ignore", ".env"), ".env")

    @unittest.skipUnless(sys.platform == "win32", "Windows wrapper")
    def test_powershell_entry_point(self):
        shell = shutil.which("pwsh") or shutil.which("powershell")
        result = subprocess.run(
            [
                shell,
                "-NoProfile",
                "-File",
                "scripts/init-project.ps1",
                "Studio Works",
                "--kind",
                "website",
            ],
            cwd=self.copy,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(
            json.loads((self.copy / "frontend/src/project.json").read_text())[
                "demoIntegration"
            ]
        )
