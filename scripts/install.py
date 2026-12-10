"""Install the allowlisted skill without overwriting existing files."""

import argparse
import shutil
import tempfile
from pathlib import Path

from release import NAME, PAYLOAD, ROOT, check


def destination(agent, project=None, home=None):
    parent = Path(project) if project is not None else (Path(home) if home else Path.home())
    if project is not None and not parent.is_dir():
        raise ValueError("The website project directory must already exist.")
    directories = {"codex": ".agents", "claude-code": ".claude"}
    return parent / directories[agent] / "skills" / NAME


def install(target, source=ROOT):
    check(source)
    target = Path(target)
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Refusing to overwrite existing installation: {target}")
    if target.resolve().is_relative_to(source.resolve()):
        raise ValueError("Choose your website project or user directory, not this package.")
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{NAME}-", dir=target.parent))
    try:
        for name in PAYLOAD:
            output = staging / name
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, output)
        # A second check avoids replacing an installation created while copying.
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"Installation appeared while copying: {target}")
        staging.rename(target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, choices=("codex", "claude-code"))
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path, help="Existing website project folder")
    scope.add_argument("--user", action="store_true", help="Install for all your projects")
    args = parser.parse_args()
    try:
        target = install(destination(args.agent, args.project))
        print(f"Installed: {target}")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
