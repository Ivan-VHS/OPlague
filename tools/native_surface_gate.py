#!/usr/bin/env python3
"""Reject browser application assets while retaining JavaScript dev tooling."""

from __future__ import annotations

import subprocess
import sys
from pathlib import PurePosixPath
from typing import Iterable

FORBIDDEN_SUFFIXES = {
    ".html", ".htm", ".xhtml", ".css", ".js", ".jsx", ".tsx",
}
FORBIDDEN_PACKAGE_NAMES = {"package.json", "package-lock.json"}


def find_violations(paths: Iterable[str]) -> list[str]:
    violations = []
    for raw_path in paths:
        path = PurePosixPath(raw_path)
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            violations.append(f"browser application file: {raw_path}")
        if path.name.lower() in FORBIDDEN_PACKAGE_NAMES:
            violations.append(f"browser runtime package manifest: {raw_path}")
    return violations


def main() -> int:
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z"],
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Native surface gate cannot list repository files: {exc}", file=sys.stderr)
        return 2

    paths = [
        item.decode("utf-8", errors="surrogateescape")
        for item in result.stdout.split(b"\0")
        if item
    ]
    violations = find_violations(paths)
    if violations:
        print("Native-only surface gate failed:")
        for violation in violations:
            print(f"- {violation}")
        return 1

    print(
        f"Native-only surface gate passed: {len(paths)} tracked files; "
        "no HTML/CSS/JavaScript app files or Node package manifests."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
