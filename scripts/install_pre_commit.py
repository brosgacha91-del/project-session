from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    hook_directory = subprocess.run(
        ["git", "rev-parse", "--git-path", "hooks"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    destination = Path(hook_directory)
    if not destination.is_absolute():
        destination = root / destination
    destination.mkdir(parents=True, exist_ok=True)
    hook = destination / "pre-commit"
    shutil.copy2(root / ".githooks" / "pre-commit", hook)
    hook.chmod(0o755)
    print(f"Installed pre-commit hook at {hook}")


if __name__ == "__main__":
    main()
