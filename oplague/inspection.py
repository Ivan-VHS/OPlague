"""Bounded, read-only INF and ZIP driver-package inspection."""

from __future__ import annotations

import errno
import hashlib
import ctypes
import os
import sys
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




_ZIG_SCAN_LIBRARY: ctypes.CDLL | None = None


def _validate_archive_scan_window(offset: int, length: int, file_size: int) -> int:
    """Validate an archive member byte window through the optional Zig native guard."""
    if os.environ.get("OPLAGUE_USE_ZIG_SCAN_GUARD") != "1":
        return offset + length

    global _ZIG_SCAN_LIBRARY
    if _ZIG_SCAN_LIBRARY is None:
        root = Path(__file__).resolve().parents[1]
        libdir = root / "zig" / "zig-out" / "lib"
        if os.name == "nt":
            library_path = libdir / "ivhs_oplague_zig.dll"
        elif sys.platform == "darwin":
            library_path = libdir / "libivhs_oplague_zig.dylib"
        else:
            library_path = libdir / "libivhs_oplague_zig.so"
        if not library_path.is_file():
            raise RuntimeError(f"Zig scan guard was enabled but its library is missing: {library_path}")
        _ZIG_SCAN_LIBRARY = ctypes.CDLL(str(library_path))
        _ZIG_SCAN_LIBRARY.ivhs_oplague_zig_abi_version.argtypes = []
        _ZIG_SCAN_LIBRARY.ivhs_oplague_zig_abi_version.restype = ctypes.c_uint32
        _ZIG_SCAN_LIBRARY.ivhs_oplague_validate_scan_window.argtypes = [
            ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64, ctypes.POINTER(ctypes.c_uint64)
        ]
        _ZIG_SCAN_LIBRARY.ivhs_oplague_validate_scan_window.restype = ctypes.c_uint8
        if _ZIG_SCAN_LIBRARY.ivhs_oplague_zig_abi_version() != 1:
            raise RuntimeError("Unsupported OPlague Zig scan-guard ABI version")

    end = ctypes.c_uint64()
    status = _ZIG_SCAN_LIBRARY.ivhs_oplague_validate_scan_window(
        offset, length, file_size, ctypes.byref(end)
    )
    if status != 0:
        raise ValueError("Archive member byte range is outside the package file")
    return int(end.value)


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
    invalid_windows_name = any(
        any(ord(character) < 32 or character in '<>:"|?*' for character in part)
        or part.endswith((".", " "))
        or part.split(".", 1)[0].rstrip(" ").upper() in {
            "CON", "PRN", "AUX", "NUL",
            *(f"COM{index}" for index in range(1, 10)),
            *(f"LPT{index}" for index in range(1, 10)),
        }
        for part in parts
    )
    if (
        not trimmed
        or any(part in {"", ".", ".."} for part in parts)
        or parsed.is_absolute()
        or "\x00" in normalized
        or re.match(r"^[A-Za-z]:", normalized)
        or invalid_windows_name
    ):
        raise ValueError(f"Unsafe archive path detected: {name}")

def _file_snapshot(path: Path) -> tuple[int, int, int, int, int]:
    info = path.stat()
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _reject_symlink_path(path: Path) -> None:
    absolute = Path(os.path.abspath(os.fspath(path)))
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"Symbolic-link package paths are not accepted: {current}")


def _assert_source_unchanged(path: Path, initial: tuple[int, int, int, int, int]) -> None:
    try:
        current = _file_snapshot(path)
    except OSError as error:
        raise ValueError(f"Package source disappeared during inspection: {path}") from error
    if current != initial:
        raise ValueError(f"Package source changed during inspection: {path}")


def inspect_package(filename: str | Path) -> dict[str, Any]:
    """Inspect INF or ZIP metadata without extracting or executing driver content."""
    path = Path(filename).expanduser()
    _reject_symlink_path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Package file not found: {path}")
    initial_snapshot = _file_snapshot(path)
    size = initial_snapshot[2]
    if size > MAX_PACKAGE_BYTES:
        raise ValueError("Package exceeds the 512 MiB inspection limit")

    suffix = path.suffix.casefold()
    report: dict[str, Any] = {
        "file_name": path.name,
        "path": str(path.resolve()),
        "size_bytes": size,
        "sha256": _hash_file(path),
        "format": suffix.lstrip(".").upper(),
    }
    _assert_source_unchanged(path, initial_snapshot)
    if suffix == ".inf":
        if size > MAX_INF_BYTES:
            raise ValueError(f"INF file is too large to inspect: {path.name}")
        raw_inf = path.read_bytes()
        decoded_inf = _decode_inf(raw_inf)
        targets = detect_inf_target_architectures(decoded_inf)
        report["inf_metadata"] = _inf(raw_inf, path.name)
        report["compatibility"] = extract_inf_compatibility(decoded_inf)
        report["architecture_targets"] = targets
        report["target_analysis"] = evaluate_driver_targets(
            current_host_architecture() or "unknown",
            targets,
        )
        _assert_source_unchanged(path, initial_snapshot)
        return report

    if suffix != ".zip":
        raise ValueError("Supported package formats are .inf and .zip")

    try:
        before = path.lstat()
    except FileNotFoundError:
        raise FileNotFoundError(f"Package file not found: {path}") from None
    if stat.S_ISLNK(before.st_mode):
        raise ValueError("Package path must not be a symbolic link")
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("Package path must be a regular file")

    try:
        with zipfile.ZipFile(path, "r") as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ARCHIVE_ENTRIES:
                raise ValueError("Archive contains too many entries")

            expanded = 0
            inf_files: list[dict[str, Any]] = []
            seen_paths: set[str] = set()
            duplicate_paths: list[str] = []
            symbolic_links: list[str] = []
            script_candidates: list[str] = []
            nested_archives: list[str] = []
            catalog_files: list[str] = []

            for entry in entries:
                _safe_archive_name(entry.filename)
                canonical_name = entry.filename.replace("\\\\", "/").rstrip("/")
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

                suffix_name = entry.filename.casefold()
                if suffix_name.endswith(
                    (".ps1", ".psm1", ".bat", ".cmd", ".vbs", ".js", ".sh", ".wsf")
                ):
                    script_candidates.append(entry.filename)
                if suffix_name.endswith((".cab", ".zip", ".7z", ".rar", ".msi")):
                    nested_archives.append(entry.filename)
                if suffix_name.endswith(".cat"):
                    catalog_files.append(entry.filename)

                expanded += entry.file_size
                if expanded > MAX_EXPANDED_BYTES:
                    raise ValueError("Archive exceeds the expanded-size inspection limit")
                if entry.file_size and not entry.compress_size:
                    raise ValueError(f"Suspicious compressed entry: {entry.filename}")
                if (
                    entry.compress_size
                    and entry.file_size / entry.compress_size > MAX_COMPRESSION_RATIO
                ):
                    raise ValueError(
                        f"Suspicious compression ratio: {entry.filename}"
                    )

                if suffix_name.endswith(".inf"):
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
                    decoded_inf = _decode_inf(raw_inf)
                    inf_files.append(
                        {
                            "file": entry.filename,
                            "metadata": _inf(raw_inf, entry.filename),
                            "compatibility": extract_inf_compatibility(decoded_inf),
                        }
                    )

            warning_count = (
                len(duplicate_paths)
                + len(symbolic_links)
                + len(script_candidates)
                + len(nested_archives)
            )
            _assert_source_unchanged(path, initial_snapshot)
            report.update(
                {
                    "entry_count": len(entries),
                    "expanded_size_bytes": expanded,
                    "inf_files": inf_files,
                    "catalog_files": catalog_files,
                    "archive_security": {
                        "schema": "oplage.archive-risk.v1",
                        "metadata_only": True,
                        "disposition": (
                            "manual_review" if warning_count else "no_structural_warnings"
                        ),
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
                    },
                    "inspection": "Metadata-only; contents were not extracted or executed",
                }
            )
            return report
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
