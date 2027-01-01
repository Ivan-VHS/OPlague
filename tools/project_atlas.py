#!/usr/bin/env python3
"""Build and validate the Markdown-only Project Atlas using Python's standard library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "project-atlas" / "atlas.json"
OUTPUT = ROOT / "PROJECT_ATLAS.md"
SCHEMA = "project-atlas.v1"


def safe_repository_path(raw: object) -> Path:
    if not isinstance(raw, str) or not raw:
        raise ValueError("repository paths must be non-empty strings")
    path = Path(raw)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe repository path: {raw}")
    resolved = (ROOT / path).resolve()
    if ROOT.resolve() not in resolved.parents and resolved != ROOT.resolve():
        raise ValueError(f"path escapes repository root: {raw}")
    if not resolved.exists():
        raise ValueError(f"referenced path does not exist: {raw}")
    return resolved


def load_manifest() -> dict:
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError("project-atlas/atlas.json is missing") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid Atlas JSON: {exc}") from exc

    if data.get("schema") != SCHEMA or data.get("version") != 1:
        raise ValueError(f"expected {SCHEMA} version 1")
    required = ("repository", "summary", "flow", "modules", "sources",
                "verification", "boundaries", "ecosystem")
    for key in required:
        if key not in data:
            raise ValueError(f"missing manifest field: {key}")

    repository = data["repository"]
    full_name = repository.get("full_name", "")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", str(full_name)):
        raise ValueError("repository.full_name must use owner/name form")
    if not repository.get("name") or not repository.get("subtitle") or not data["summary"]:
        raise ValueError("repository name, subtitle and summary are required")

    module_ids = [item.get("id") for item in data["modules"]]
    if not module_ids or any(not item for item in module_ids) or len(module_ids) != len(set(module_ids)):
        raise ValueError("modules must have unique non-empty ids")

    for section in ("flow", "modules", "sources", "verification", "boundaries", "ecosystem"):
        if not isinstance(data[section], list):
            raise ValueError(f"{section} must be an array")

    for section in ("modules", "sources", "native_surfaces"):
        for item in data.get(section, []):
            safe_repository_path(item.get("path"))

    for item in data["verification"]:
        if not item.get("label") or not item.get("command"):
            raise ValueError("every verification entry needs label and command")
    for item in data["ecosystem"]:
        if not item.get("name") or not re.fullmatch(
            r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", str(item.get("full_name", ""))
        ):
            raise ValueError("every ecosystem edge needs name and owner/repository")
    return data


def cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def render_markdown(data: dict) -> str:
    repository = data["repository"]
    full_name = repository["full_name"]
    lines = [
        f"# {repository['name']} — Project Atlas",
        "",
        f"> {repository['subtitle']}",
        "",
        f"**Repository:** [{full_name}](https://github.com/{full_name})  ",
        f"**Type:** {repository.get('kind', 'Native application')}  ",
        f"**Mission:** {data['summary']}",
        "",
        "## System flow",
        "",
    ]
    for index, item in enumerate(data["flow"], 1):
        lines.append(f"{index:02d}. **{cell(item['label'])}** — {cell(item['detail'])}")

    lines.extend([
        "",
        "## Native application interfaces",
        "",
        "| Surface | Source | Responsibility |",
        "|---|---|---|",
    ])
    for item in data.get("native_surfaces", []):
        path = item["path"]
        lines.append(
            f"| **{cell(item['title'])}** | [{cell(path)}]({path}) | "
            f"{cell(item['description'])} |"
        )

    lines.extend([
        "",
        "## Product modules",
        "",
        "| Module | Source |",
        "|---|---|",
    ])
    for item in data["modules"]:
        path = item["path"]
        lines.append(f"| **{cell(item['title'])}** | [{cell(path)}]({path}) |")

    lines.extend([
        "",
        "## Source of truth",
        "",
        "| Source | Kind | Purpose | Path |",
        "|---|---|---|---|",
    ])
    for item in data["sources"]:
        path = item["path"]
        lines.append(
            f"| **{cell(item['label'])}** | {cell(item.get('kind', 'source'))} | "
            f"{cell(item.get('note', ''))} | [{cell(path)}]({path}) |"
        )

    lines.extend(["", "## Verification", ""])
    for item in data["verification"]:
        lines.extend([
            f"### {cell(item['label'])}",
            "",
            f"> {item['command']}",
            "",
            item.get("scope", ""),
            "",
        ])

    lines.extend(["## Boundaries", ""])
    for item in data["boundaries"]:
        lines.extend([f"### {cell(item['title'])}", "", item["detail"], ""])

    lines.extend([
        "## Ecosystem links",
        "",
        "| Repository | Responsibility |",
        "|---|---|",
    ])
    for item in data["ecosystem"]:
        full = item["full_name"]
        lines.append(f"| [{cell(item['name'])}](https://github.com/{full}) | {cell(item['role'])} |")

    lines.extend([
        "",
        "---",
        "",
        "Generated from project-atlas/atlas.json by tools/project_atlas.py.",
        "This is a Markdown architecture map. Application interfaces are native Python/Tk and compiled Rust/Slint surfaces.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="validate the manifest and referenced paths")
    commands.add_parser("build", help="generate PROJECT_ATLAS.md")
    commands.add_parser("check", help="compare the committed Markdown map with the manifest")
    args = parser.parse_args()

    try:
        data = load_manifest()
        expected = render_markdown(data)
        if args.command == "validate":
            print(
                f"Atlas valid: {data['repository']['full_name']} "
                f"({len(data['modules'])} modules, {len(data['sources'])} sources, "
                f"{len(data.get('native_surfaces', []))} native surfaces)"
            )
            return 0
        if args.command == "build":
            OUTPUT.write_text(expected, encoding="utf-8", newline="\n")
            print(f"Built {OUTPUT.relative_to(ROOT)}")
            return 0
        if not OUTPUT.exists():
            print("Atlas Markdown is missing. Run: python tools/project_atlas.py build", file=sys.stderr)
            return 1
        if OUTPUT.read_text(encoding="utf-8") != expected:
            print("Atlas Markdown differs from the manifest. Run: python tools/project_atlas.py build", file=sys.stderr)
            return 1
        print(f"Atlas manifest and Markdown map are consistent: {OUTPUT.relative_to(ROOT)}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Project Atlas error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
