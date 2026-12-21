"""Bounded, read-only INF and ZIP driver-package inspection."""

from __future__ import annotations

import errno
import hashlib
import os
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any, BinaryIO

from tools.architecture_profiles import (
    current_host_architecture,
    detect_inf_target_architectures,
    evaluate_driver_targets,
)
from tools.device_graph import extract_inf_compatibility

MAX_PACKAGE_BYTES = 512 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 10_000
MAX_EXPANDED_BYTES = 2 * 1024 * 1024 * 1024
MAX_INF_BYTES = 2 * 1024 * 1024
MAX_COMPRESSION_RATIO = 200


def parse_inf_text(content: str) -> dict[str, str]:
    """Extract selected values from the [Version] section of a Windows INF."""
    values: dict[str, str] = {}
    active = False
    wanted = {"provider", "class", "classguid", "driverver", "catalogfile", "catalogfile.nt"}
    for raw in content.lstrip("\ufeff").splitlines():
        line = raw.strip()
        if not line or line.startswith((";", "#")):
            continue
        if line.startswith("[") and line.endswith("]"):
            active = line[1:-1].strip().casefold() == "version"
        elif active and "=" in line:
            key, value = line.split("=", 1)
            key = key.strip().casefold()
            if key in wanted and key not in values:
                values[key] = value.strip().strip('"')
    return values


def _decode_inf(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def _hash_open_file(stream: BinaryIO, maximum: int) -> tuple[str, int]:
    """Hash a bounded file from its already-open descriptor."""
    digest = hashlib.sha256()
    total = 0
    stream.seek(0)
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        total += len(chunk)
        if total > maximum:
            raise ValueError("Package exceeds the 512 MiB inspection limit")
        digest.update(chunk)
    stream.seek(0)
    return digest.hexdigest(), total


def _inf(data: bytes, label: str) -> dict[str, str]:
    if len(data) > MAX_INF_BYTES:
        raise ValueError(f"INF file is too large to inspect: {label}")
    return parse_inf_text(_decode_inf(data))


def _safe_archive_name(name: str) -> None:
    """Reject archive member names that cannot be safely represented portably."""
    normalized = name.replace("\\", "/")
    trimmed = normalized[:-1] if normalized.endswith("/") else normalized
    parts = trimmed.split("/")
    parsed = PurePosixPath(trimmed)
    if (
        not trimmed
        or any(part in {"", ".", ".."} for part in parts)
        or parsed.is_absolute()
        or "\x00" in normalized
        or re.match(r"^[A-Za-z]:", normalized)
    ):
        raise ValueError(f"Unsafe archive path detected: {name}")


def _inspect_inf_file(stream: BinaryIO, path: Path, size: int, digest: str) -> dict[str, Any]:
    if size > MAX_INF_BYTES:
        raise ValueError(f"INF file is too large to inspect: {path.name}")
    stream.seek(0)
    raw_inf = stream.read(MAX_INF_BYTES + 1)
    if len(raw_inf) > MAX_INF_BYTES or len(raw_inf) != size:
        raise ValueError(f"INF file changed or exceeded its declared bound: {path.name}")
    text = _decode_inf(raw_inf)
    targets = detect_inf_target_architectures(text)
    return {
        "file_name": path.name,
        "path": str(path.resolve()),
        "size_bytes": size,
        "sha256": digest,
        "format": "INF",
        "inf_metadata": _inf(raw_inf, path.name),
        "compatibility": extract_inf_compatibility(text),
        "architecture_targets": targets,
        "target_analysis": evaluate_driver_targets(current_host_architecture() or "unknown", targets),
    }


def inspect_package(filename: str | Path) -> dict[str, Any]:
    """Inspect INF or ZIP metadata without extracting or executing driver content.

    The package is opened once and the same file descriptor is used for hashing
    and ZIP/INF reads. Symlinks, non-regular files and files that change identity
    between the initial lookup and open are rejected.
    """
    path = Path(filename).expanduser()
    try:
        before = path.lstat()
    except FileNotFoundError:
        raise FileNotFoundError(f"Package file not found: {path}") from None
    if stat.S_ISLNK(before.st_mode):
        raise ValueError("Package path must not be a symbolic link")
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("Package path must be a regular file")

    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    try:
        descriptor = os.open(path, flags)
    except OSError as error:
        no_follow_error = getattr(errno, "ELOOP", None)
        if no_follow_error is not None and error.errno == no_follow_error:
            raise ValueError("Package path must not be a symbolic link") from error
        raise

    with os.fdopen(descriptor, "rb") as stream:
        opened = os.fstat(stream.fileno())
        if not stat.S_ISREG(opened.st_mode):
            raise ValueError("Package path must be a regular file")
        if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError("Package path changed while it was being opened")
        if opened.st_size > MAX_PACKAGE_BYTES:
            raise ValueError("Package exceeds the 512 MiB inspection limit")

        digest, bytes_read = _hash_open_file(stream, MAX_PACKAGE_BYTES)
        if bytes_read != opened.st_size:
            raise ValueError("Package changed while it was being hashed")

        suffix = path.suffix.casefold()
        if suffix == ".inf":
            return _inspect_inf_file(stream, path, bytes_read, digest)
        if suffix != ".zip":
            raise ValueError("Supported package formats are .inf and .zip")

        try:
            with zipfile.ZipFile(stream) as archive:
                entries = archive.infolist()
                if len(entries) > MAX_ARCHIVE_ENTRIES:
                    raise ValueError("Archive contains more than 10,000 entries")

                expanded = 0
                inf_files: list[dict[str, Any]] = []
                catalog_files: list[str] = []
                seen_paths: set[str] = set()
                duplicate_paths: list[str] = []
                symbolic_links: list[str] = []
                script_candidates: list[str] = []
                nested_archives: list[str] = []

                for entry in entries:
                    _safe_archive_name(entry.filename)
                    canonical_name = entry.filename.replace("\\", "/").rstrip("/")
                    folded_name = canonical_name.casefold()
                    if folded_name in seen_paths:
                        duplicate_paths.append(entry.filename)
                        continue
                    seen_paths.add(folded_name)

                    mode = (entry.external_attr >> 16) & 0xFFFF
                    file_type = stat.S_IFMT(mode)
                    if file_type == stat.S_IFLNK:
                        symbolic_links.append(entry.filename)
                        continue
                    if file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
                        raise ValueError(
                            f"Non-regular archive entry is not allowed: {entry.filename}"
                        )
                    if entry.is_dir():
                        if file_type not in (0, stat.S_IFDIR):
                            raise ValueError(
                                f"Archive directory has an invalid file type: {entry.filename}"
                            )
                        continue
                    if file_type != 0 and file_type != stat.S_IFREG:
                        raise ValueError(
                            f"Non-regular archive entry is not allowed: {entry.filename}"
                        )
                    if entry.flag_bits & 0x1:
                        raise ValueError(
                            f"Encrypted archive entry is not supported: {entry.filename}"
                        )

                    expanded += entry.file_size
                    if expanded > MAX_EXPANDED_BYTES:
                        raise ValueError("Archive exceeds the expanded-size inspection limit")
                    if entry.file_size and not entry.compress_size:
                        raise ValueError(f"Suspicious compressed entry: {entry.filename}")
                    if (
                        entry.compress_size
                        and entry.file_size / entry.compress_size > MAX_COMPRESSION_RATIO
                    ):
                        raise ValueError(f"Suspicious compression ratio: {entry.filename}")

                    member_suffix = PurePosixPath(entry.filename).suffix.casefold()
                    if member_suffix in {".ps1", ".psm1", ".bat", ".cmd", ".vbs", ".js", ".wsf", ".sh"}:
                        script_candidates.append(entry.filename)
                    if member_suffix in {".cab", ".zip", ".7z", ".rar", ".msi"}:
                        nested_archives.append(entry.filename)
                    if member_suffix == ".cat":
                        catalog_files.append(entry.filename)

                    if member_suffix == ".inf":
                        if entry.file_size > MAX_INF_BYTES:
                            raise ValueError(
                                f"INF file is too large to inspect: {entry.filename}"
                            )
                        with archive.open(entry, "r") as source:
                            raw_inf = source.read(MAX_INF_BYTES + 1)
                        if len(raw_inf) > MAX_INF_BYTES or len(raw_inf) != entry.file_size:
                            raise ValueError(
                                f"INF entry size does not match its declared bound: {entry.filename}"
                            )
                        text = _decode_inf(raw_inf)
                        targets = detect_inf_target_architectures(text)
                        inf_files.append({
                            "file": entry.filename,
                            "metadata": _inf(raw_inf, entry.filename),
                            "compatibility": extract_inf_compatibility(text),
                            "architecture_targets": targets,
                            "target_analysis": evaluate_driver_targets(
                                current_host_architecture() or "unknown", targets
                            ),
                        })

                warning_count = (
                    len(duplicate_paths) + len(symbolic_links)
                    + len(script_candidates) + len(nested_archives)
                )
                archive_security = {
                    "schema": "oplage.archive-risk.v1",
                    "metadata_only": True,
                    "disposition": "manual_review" if warning_count else "no_metadata_flags",
                    "duplicate_paths": duplicate_paths,
                    "symbolic_links": symbolic_links,
                    "script_candidates": script_candidates,
                    "nested_archives": nested_archives,
                    "warning_count": warning_count,
                    "limitations": [
                        "Metadata-only classification; no archive member was extracted or executed",
                        "not malware detection",
                        "does not establish publisher trust",
                    ],
                }
                return {
                    "file_name": path.name,
                    "path": str(path.resolve()),
                    "size_bytes": bytes_read,
                    "sha256": digest,
                    "format": "ZIP",
                    "entry_count": len(entries),
                    "expanded_size_bytes": expanded,
                    "inf_files": inf_files,
                    "catalog_files": catalog_files,
                    "archive_security": archive_security,
                    "inspection": "Metadata-only; contents were not extracted or executed",
                }
        except zipfile.BadZipFile as error:
            raise ValueError(f"Invalid ZIP archive: {error}") from error


__all__ = [
    "MAX_PACKAGE_BYTES",
    "MAX_ARCHIVE_ENTRIES",
    "MAX_EXPANDED_BYTES",
    "MAX_INF_BYTES",
    "MAX_COMPRESSION_RATIO",
    "parse_inf_text",
    "inspect_package",
]
