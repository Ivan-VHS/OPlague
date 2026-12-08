"""Bounded, ordered batch preflight for read-only driver package inspection.

The batch runner processes one file at a time. It checks source identity again
after each injected inspection so a path swap or mutation is not silently
reported as a stable read-only snapshot.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
import stat
from typing import Any

MAX_PACKAGES = 64
MAX_PACKAGE_BYTES = 512 * 1024 * 1024
MAX_BATCH_SOURCE_BYTES = 8 * 1024 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class BatchInspectionBudget:
    max_packages: int = MAX_PACKAGES
    max_package_bytes: int = MAX_PACKAGE_BYTES
    max_total_source_bytes: int = MAX_BATCH_SOURCE_BYTES

    def validate(self) -> None:
        for name, value in (
            ("max_packages", self.max_packages),
            ("max_package_bytes", self.max_package_bytes),
            ("max_total_source_bytes", self.max_total_source_bytes),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")


def _source_identity(path: Path) -> tuple[int, int, int, int, int]:
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode):
        raise ValueError(f"package source must not be a symbolic-link; a regular file is required: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"package source is no longer a regular file: {path}")
    return (
        int(info.st_dev),
        int(info.st_ino),
        int(info.st_size),
        int(info.st_mtime_ns),
        int(info.st_ctime_ns),
    )


def inspect_batch(
    sources: Sequence[str | Path],
    inspector: Callable[[str | Path], dict[str, Any]],
    *,
    budget: BatchInspectionBudget = BatchInspectionBudget(),
) -> list[dict[str, Any]]:
    """Preflight the full batch, then inspect in supplied order, one at a time.

    No package is inspected until every selected path and aggregate byte budget
    has passed preflight. The injected inspector must itself remain read-only.
    Each source must retain its file identity for the duration of its inspection.
    """
    budget.validate()
    if not isinstance(sources, (list, tuple)) or not sources:
        raise ValueError("select at least one driver package")
    if len(sources) > budget.max_packages:
        raise ValueError(f"batch contains more than {budget.max_packages} packages")
    if not callable(inspector):
        raise TypeError("inspector must be callable")

    normalized: list[tuple[Path, tuple[int, int, int, int, int]]] = []
    total_bytes = 0
    for source in sources:
        path = Path(source).expanduser()
        identity = _source_identity(path)
        size = identity[2]
        suffix = path.suffix.casefold()
        if suffix not in {".inf", ".zip"}:
            raise ValueError(f"unsupported package extension: {path.suffix or '<none>'}")
        if size > budget.max_package_bytes:
            raise ValueError(f"package exceeds the {budget.max_package_bytes}-byte batch limit: {path.name}")
        total_bytes += size
        if total_bytes > budget.max_total_source_bytes:
            raise ValueError("selected packages exceed the aggregate batch byte budget")
        normalized.append((path, identity))

    reports: list[dict[str, Any]] = []
    for path, before in normalized:
        report = inspector(path)
        after = _source_identity(path)
        if after != before:
            raise RuntimeError(f"package source changed during read-only inspection: {path.name}")
        reports.append(report)
    return reports
