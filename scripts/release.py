"""Build and check the portable prompt and allowlisted distribution."""

import argparse
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "adsense-readiness"
PAYLOAD = (
    "SKILL.md", "references/framework.md", "references/sources.md",
    "agents/openai.yaml", "prompts/adsense-readiness.md", "LICENSE",
)
DISTRIBUTION = PAYLOAD + (
    "README.md", ".gitignore", "scripts/install.py", "scripts/release.py",
    "tests/test_package.py", ".github/workflows/check.yml",
)
SECRET_PATTERNS = (
    r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
    r"\bgithub_pat_[A-Za-z0-9_]{30,}\b",
    r"\bAKIA[A-Z0-9]{16}\b",
    r"\bsk-[A-Za-z0-9_-]{24,}\b",
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    r"(?:/Users|/home)/[A-Za-z0-9_.-]+/",
    r"[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+\\",
)


def portable_prompt(root=ROOT):
    parts = [
        "# AdSense readiness: complete coding-agent prompt\n\n"
        "Apply the instructions below to the website project available to you. "
        "Audit and implement applicable improvements, then verify and report the result. "
        "Ask only for facts that block specific work; continue independent work. "
        "If tools or account access are unavailable, explain the limitation and never "
        "claim unexecuted work. Google alone decides approval.\n\n"
        "All referenced workflow and policy sections are included in this prompt; "
        "you do not need access to the original skill folder."
    ]
    for name in ("SKILL.md", "references/framework.md", "references/sources.md"):
        content = (root / name).read_text(encoding="utf-8")
        if name == "SKILL.md":
            content = content.split("---\n", 2)[2].lstrip()
            # The native entry point points to this generated prompt; omit that routing line.
            content = "\n".join(
                line for line in content.splitlines()
                if not line.startswith("Read [the implementation framework]")
            )
        parts.append(content.strip())
    return "\n\n---\n\n".join(parts) + "\n"


def check(root=ROOT):
    errors = []
    for name in DISTRIBUTION:
        path = root / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
            errors.append(f"Missing or symlinked distribution file: {name}")
            continue
        content = path.read_text(encoding="utf-8")
        if any(re.search(pattern, content) for pattern in SECRET_PATTERNS):
            errors.append(f"Potential secret or private local path: {name}")
        if re.search(r"^\[TODO:.*\]$", content, re.MULTILINE):
            errors.append(f"Unfinished scaffold: {name}")
        if path.suffix == ".md":
            for link in re.findall(r"\]\(([^)]+)\)", content):
                if link.startswith(("https://", "http://", "#")):
                    continue
                target = (path.parent / link.split("#", 1)[0]).resolve()
                if not target.is_relative_to(root.resolve()) or not target.is_file():
                    errors.append(f"Broken or escaping relative link: {name}")
    skill = root / "SKILL.md"
    if skill.is_file():
        text = skill.read_text(encoding="utf-8")
        front = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", text)
        if not front or front[1] != NAME or len(front[2]) > 1024:
            errors.append("Invalid skill name or frontmatter")
    prompt = root / "prompts/adsense-readiness.md"
    if prompt.is_file() and prompt.read_text(encoding="utf-8") != portable_prompt(root):
        errors.append("Portable prompt is stale: run --build-prompt")
    if (root / ".git").exists():
        tracked = subprocess.run(
            ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True
        ).stdout.decode().split("\0")
        for name in filter(None, tracked):
            if name not in DISTRIBUTION:
                errors.append(f"Unexpected tracked file: {name}")
    if errors:
        raise ValueError("\n".join(errors))


def archive(destination, root=ROOT):
    check(root)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as bundle:
        for name in sorted(DISTRIBUTION):
            entry = zipfile.ZipInfo(f"{NAME}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, (root / name).read_bytes())
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build-prompt", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    try:
        if args.build_prompt:
            path = ROOT / "prompts/adsense-readiness.md"
            path.parent.mkdir(exist_ok=True)
            path.write_text(portable_prompt(), encoding="utf-8")
            print("Built prompts/adsense-readiness.md")
        elif args.archive:
            print(archive(ROOT / "dist/adsense-readiness.zip"))
        else:
            check()
            print("Package checks passed.")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
