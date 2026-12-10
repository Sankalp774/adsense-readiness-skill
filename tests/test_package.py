"""Exercise installation, portable packaging, and publication boundaries."""

import hashlib
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import release
import install


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.temp = Path(self.workspace.name)

    def source_copy(self):
        import shutil
        source = self.temp / "package"
        for name in release.DISTRIBUTION:
            target = source / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        return source

    def test_current_package(self):
        release.check()

    def test_generated_prompt_is_complete_and_current(self):
        prompt = release.portable_prompt()
        self.assertEqual((ROOT / "prompts/adsense-readiness.md").read_text(encoding="utf-8"), prompt)
        for name in ("references/framework.md", "references/sources.md"):
            self.assertIn((ROOT / name).read_text(encoding="utf-8").strip(), prompt)
        self.assertNotIn("](" + "references/", prompt)
        self.assertNotIn("](" + "prompts/", prompt)

    def test_stale_prompt_is_rejected(self):
        source = self.source_copy()
        with (source / "references/framework.md").open("a", encoding="utf-8") as file:
            file.write("\nNew policy discussion.\n")
        with self.assertRaisesRegex(ValueError, "stale"):
            release.check(source)

    def test_missing_file_is_rejected(self):
        source = self.source_copy()
        (source / "LICENSE").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            release.check(source)

    def test_broken_reference_is_rejected(self):
        source = self.source_copy()
        with (source / "README.md").open("a", encoding="utf-8") as file:
            file.write("\n[missing](missing.md)\n")
        with self.assertRaisesRegex(ValueError, "relative link"):
            release.check(source)

    def test_relative_reference_cannot_escape_package(self):
        source = self.source_copy()
        (self.temp / "outside.md").write_text("outside", encoding="utf-8")
        with (source / "README.md").open("a", encoding="utf-8") as file:
            file.write("\n[outside](../outside.md)\n")
        with self.assertRaisesRegex(ValueError, "escaping"):
            release.check(source)

    def test_embedded_token_is_rejected_without_echoing_secret(self):
        source = self.source_copy()
        token = "ghp_" + "a" * 36
        with (source / "README.md").open("a", encoding="utf-8") as file:
            file.write(token)
        with self.assertRaisesRegex(ValueError, "Potential secret") as result:
            release.check(source)
        self.assertNotIn(token, str(result.exception))

    def test_tracked_environment_file_is_rejected(self):
        source = self.source_copy()
        subprocess.run(["git", "init", "--quiet"], cwd=source, check=True)
        (source / ".env").write_text("DEMO=value\n", encoding="utf-8")
        subprocess.run(["git", "add", "--force", ".env"], cwd=source, check=True)
        with self.assertRaisesRegex(ValueError, "Unexpected tracked file"):
            release.check(source)

    def test_environment_and_private_key_files_are_ignored(self):
        source = self.source_copy()
        subprocess.run(["git", "init", "--quiet"], cwd=source, check=True)
        candidates = [".env", ".env.local", "server.key", "certificate.pem", ".claude/settings.local.json"]
        result = subprocess.run(["git", "check-ignore", "--stdin", "-z"], cwd=source,
                                input=("\0".join(candidates) + "\0").encode(),
                                capture_output=True, check=True)
        self.assertEqual(set(result.stdout.decode().rstrip("\0").split("\0")), set(candidates))

    def test_project_install_for_both_agents(self):
        for agent, directory in (("codex", ".agents"), ("claude-code", ".claude")):
            with self.subTest(agent=agent):
                project = self.temp / f"{agent} website with spaces"
                project.mkdir()
                target = install.destination(agent, project)
                self.assertEqual(target, project / directory / "skills/adsense-readiness")
                install.install(target)
                actual = {str(path.relative_to(target)).replace("\\", "/")
                          for path in target.rglob("*") if path.is_file()}
                self.assertEqual(actual, set(release.PAYLOAD))
                for name in release.PAYLOAD:
                    self.assertEqual((target / name).read_bytes(), (ROOT / name).read_bytes())

    def test_user_install_destination_uses_home(self):
        for agent, directory in (("codex", ".agents"), ("claude-code", ".claude")):
            with self.subTest(agent=agent):
                target = install.destination(agent, home=self.temp)
                self.assertEqual(target, self.temp / directory / "skills/adsense-readiness")
                install.install(target)
                self.assertTrue((target / "SKILL.md").is_file())

    def test_missing_project_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must already exist"):
            install.destination("codex", self.temp / "missing")

    def test_existing_installation_is_untouched(self):
        target = self.temp / "existing"
        target.mkdir()
        (target / "SKILL.md").write_text("custom edits", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            install.install(target)
        self.assertEqual((target / "SKILL.md").read_text(), "custom edits")
        self.assertEqual(len(list(target.iterdir())), 1)

    def test_cannot_install_inside_distribution(self):
        with self.assertRaisesRegex(ValueError, "not this package"):
            install.install(ROOT / "nested-install")

    def test_failed_copy_cleans_only_staging(self):
        target = self.temp / "skills/adsense-readiness"
        with patch("install.shutil.copyfile", side_effect=OSError("simulated disk failure")):
            with self.assertRaisesRegex(OSError, "simulated"):
                install.install(target)
        self.assertFalse(target.exists())
        self.assertEqual(list(target.parent.iterdir()), [])

    def test_archive_is_reproducible_and_allowlisted(self):
        source = self.source_copy()
        (source / ".env").write_text("PRIVATE=not-for-release", encoding="utf-8")
        (source / "notes.log").write_text("local notes", encoding="utf-8")
        first = release.archive(self.temp / "one.zip", source)
        second = release.archive(self.temp / "two.zip", source)
        self.assertEqual(hashlib.sha256(first.read_bytes()).digest(),
                         hashlib.sha256(second.read_bytes()).digest())
        with zipfile.ZipFile(first) as bundle:
            self.assertEqual(set(bundle.namelist()),
                             {f"adsense-readiness/{name}" for name in release.DISTRIBUTION})
            for name in bundle.namelist():
                self.assertNotIn("..", Path(name).parts)
                self.assertFalse(name.startswith("/"))

    def test_extracted_archive_installs_without_original_checkout(self):
        bundle_path = release.archive(self.temp / "release.zip")
        with zipfile.ZipFile(bundle_path) as bundle:
            bundle.extractall(self.temp / "extract")
        extracted = self.temp / "extract/adsense-readiness"
        project = self.temp / "website"
        project.mkdir()
        result = subprocess.run([sys.executable, str(extracted / "scripts/install.py"),
                                 "--agent", "codex", "--project", str(project)],
                                cwd=self.temp, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((project / ".agents/skills/adsense-readiness/SKILL.md").is_file())

    def test_cli_requires_explicit_scope(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"),
                                 "--agent", "codex"], text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
