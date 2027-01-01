"""Fail if a built package holds files that should never ship.

Usage: python .github/scripts/check_dist.py dist/

Looks inside every .tar.gz (sdist) and .whl (wheel) in the folder and
stops the release if it finds local settings or secret files, such as
Claude Code's .claude/ folder or a .env file.
"""

import re
import sys
import tarfile
import zipfile
from pathlib import Path

# Paths that must never be inside a package. Matched against each
# file's path inside the archive.
FORBIDDEN = [
    (re.compile(r"(^|/)\.claude(/|$)"), "Claude Code local settings"),
    (re.compile(r"(^|/)\.env$"), ".env file"),
    (re.compile(r"(^|/)\.env\.(?!example$)[^/]+$"), ".env.* file"),
    (re.compile(r"(^|/)\.?venv(/|$)"), "virtual environment"),
    (re.compile(r"(^|/)\.git(/|$)"), "git folder"),
    (re.compile(r"(^|/)\.(pypirc|netrc|npmrc)$"), "credentials file"),
    (re.compile(r"\.(pem|key|p12|pfx)$"), "key or certificate"),
    (re.compile(r"(^|/)id_(rsa|dsa|ecdsa|ed25519)"), "SSH key"),
    (re.compile(r"settings\.local\.json$"), "local settings file"),
]


def names_in(archive: Path) -> list[str]:
    if archive.name.endswith(".tar.gz"):
        with tarfile.open(archive) as tf:
            return tf.getnames()
    if archive.suffix == ".whl":
        with zipfile.ZipFile(archive) as zf:
            return zf.namelist()
    return []


def main(folder: str) -> int:
    archives = sorted(Path(folder).glob("*.tar.gz")) + sorted(Path(folder).glob("*.whl"))
    if not archives:
        print(f"No .tar.gz or .whl files found in {folder}")
        return 1

    problems = []
    for archive in archives:
        for name in names_in(archive):
            for pattern, label in FORBIDDEN:
                if pattern.search(name):
                    problems.append(f"{archive.name}: {name}  ({label})")

    if problems:
        print("Release stopped. These files should not be in the package:")
        for p in problems:
            print("  " + p)
        return 1

    print(f"Clean: checked {len(archives)} file(s), nothing forbidden found.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "dist"))
