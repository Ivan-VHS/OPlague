"""Compile-time access to the Oplag Fundamental Atoms registry.

Oplag records atom references in static manifests only. It does not execute
hardware operations, load native libraries, or provision infrastructure.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

_CATALOG_PATH = Path(__file__).resolve().parents[1] / "fundamental_atoms.v1.json"


class FundamentalAtomError(ValueError):
    """An atom ID is unknown or the shared registry is invalid."""


@dataclass(frozen=True, slots=True)
class AtomDefinition:
    id: str
    ordinal: int
    domain: str
    name: str
    label_ru: str
    definition_ru: str
    execution_class: str


@lru_cache(maxsize=1)
def _load_atoms() -> dict[str, AtomDefinition]:
    try:
        raw = json.loads(_CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise FundamentalAtomError(f"cannot read atom registry: {error}") from error
    if raw.get("schema") != "ivan-vhs.fundamental-atoms.v1" or raw.get("atom_count") != 136:
        raise FundamentalAtomError("unsupported Fundamental Atoms registry")
    entries: dict[str, AtomDefinition] = {}
    for item in raw.get("atoms", []):
        try:
            entry = AtomDefinition(**item)
        except (TypeError, KeyError) as error:
            raise FundamentalAtomError("malformed atom registry entry") from error
        if entry.id in entries or entry.ordinal != len(entries) + 1:
            raise FundamentalAtomError("duplicate atom ID or non-canonical ordinal")
        entries[entry.id] = entry
    if len(entries) != 136:
        raise FundamentalAtomError("registry must contain exactly 136 atoms")
    return entries


def get_atom(atom_id: str) -> AtomDefinition:
    """Resolve a canonical atom ID without granting it execution authority."""
    if not isinstance(atom_id, str):
        raise TypeError("atom_id must be a string")
    try:
        return _load_atoms()[atom_id]
    except KeyError as error:
        raise FundamentalAtomError(f"unknown atom ID: {atom_id}") from error


def validate_atom_ids(atom_ids: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    """Validate and return unique atom IDs in canonical ordinal order."""
    if not isinstance(atom_ids, (list, tuple)):
        raise TypeError("atom_ids must be a list or tuple of strings")
    seen: set[str] = set()
    for atom_id in atom_ids:
        if atom_id in seen:
            raise FundamentalAtomError(f"duplicate atom ID: {atom_id}")
        get_atom(atom_id)
        seen.add(atom_id)
    return tuple(sorted(seen, key=lambda item: _load_atoms()[item].ordinal))
