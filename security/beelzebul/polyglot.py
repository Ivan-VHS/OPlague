"""Bounded, read-only 33-module Beelzebul polyglot scanner."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

SCHEMA = "beelzebul.polyglot-report.v1"
MODULE_PACK = "BEELZEBUL-POLYGLOT-33"
TEXT_SUFFIXES = {
    ".py", ".pyi", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp",
    ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".cs",
    ".rpr", ".opl", ".oplag", ".sh", ".ps1", ".bat", ".cmd",
    ".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".conf",
    ".xml", ".html", ".md", ".txt", ".properties", ".gradle",
    ".lock", ".dockerfile",
}
IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", "build",
    "dist", "target", ".pytest_cache", ".mypy_cache", ".tox", "out",
}
EICAR = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
MAX_TEXT_SAMPLE = 2 * 1024 * 1024
CHUNK_BYTES = 64 * 1024
SEVERITY_WEIGHT = {"critical": 25, "high": 12, "medium": 5, "low": 1}


@dataclass(frozen=True, slots=True)
class ModuleSpec:
    module_id: str
    name: str
    area: str
    description: str
    severity: str = "info"
    pattern: str | None = None
    suffixes: tuple[str, ...] = ()


MODULES = (
    ModuleSpec("BZ-001", "Path boundary", "core", "Reject symlink roots and traversal; do not follow linked entries."),
    ModuleSpec("BZ-002", "Resource budget", "core", "Bound file count, depth, per-file bytes, aggregate bytes and findings."),
    ModuleSpec("BZ-003", "Streaming SHA-256", "core", "Hash inspected files incrementally without loading whole files into memory."),
    ModuleSpec("BZ-004", "Local signature matcher", "core", "Match caller-supplied local SHA-256 indicators; no network feed is fetched."),
    ModuleSpec("BZ-005", "EICAR test detector", "core", "Detect the standard antivirus test string across read-buffer boundaries.", "high"),
    ModuleSpec("BZ-006", "Binary format mismatch", "binary", "Identify PE/ELF/Mach-O magic hidden behind a misleading text extension.", "medium"),
    ModuleSpec("BZ-007", "Read-only inspection boundary", "core", "Never execute, delete, move, repair or modify scanned artifacts."),
    ModuleSpec("BZ-008", "Credential literal", "secrets", "Detect secret-like assignments and cloud key identifiers; redact matched values.", "high",
               r"(?i)(?:\bAKIA[0-9A-Z]{16}\b|\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd|auth[_-]?token)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"])"),
    ModuleSpec("BZ-009", "Private key material", "secrets", "Detect private-key PEM headers without emitting key contents.", "critical",
               r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ModuleSpec("BZ-010", "Bidirectional control", "source", "Detect Unicode controls that can disguise source-code order.", "high",
               r"[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]"),
    ModuleSpec("BZ-011", "Zero-width source character", "source", "Detect invisible Unicode and byte-order characters.", "medium",
               r"[\u200b\u200c\u200d\u2060\ufeff]"),
    ModuleSpec("BZ-012", "Unresolved merge marker", "source", "Detect unresolved version-control conflict markers.", "high",
               r"(?m)^(?:<<<<<<< |=======\s*$|>>>>>>> )"),
    ModuleSpec("BZ-013", "Dynamic expression execution", "source", "Flag dynamic eval/exec sinks for manual trust-boundary review.", "high",
               r"\b(?:eval|exec)\s*\(", (".py", ".js", ".jsx", ".ts", ".tsx", ".php", ".rb")),
    ModuleSpec("BZ-014", "Unsafe deserialization", "source", "Flag common unsafe object and YAML deserialization entry points.", "high",
               r"\b(?:pickle\.(?:load|loads)|yaml\.load|ObjectInputStream|readObject\s*\(|BinaryFormatter|NetDataContractSerializer)\b"),
    ModuleSpec("BZ-015", "TLS validation disabled", "source", "Flag disabled TLS certificate or hostname validation.", "high",
               r"(?i)(?:verify\s*=\s*False|check_hostname\s*=\s*False|TrustAll(?:Certs|Hosts)|DangerousAcceptAnyServerCertificateValidator)"),
    ModuleSpec("BZ-016", "Weak digest primitive", "source", "Flag MD5/SHA-1 use in source code; review compatibility context.", "medium",
               r"(?i)(?:hashlib\.(?:md5|sha1)\s*\(|MessageDigest\.getInstance\s*\(\s*['\"](?:MD5|SHA-?1)['\"]|createHash\s*\(\s*['\"]sha1['\"])"),
    ModuleSpec("BZ-017", "C/C++ unsafe API", "native", "Flag high-risk legacy C APIs and direct shell invocation.", "high",
               r"\b(?:gets|strcpy|strcat|sprintf|system|popen)\s*\(", (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp")),
    ModuleSpec("BZ-018", "Java process launch", "java", "Flag direct Runtime.exec and ProcessBuilder launch sites.", "high",
               r"(?:Runtime\.getRuntime\s*\(\s*\)\s*\.exec\s*\(|new\s+ProcessBuilder\s*\()", (".java",)),
    ModuleSpec("BZ-019", "Java serialization boundary", "java", "Flag Java native object deserialization and XMLDecoder.", "high",
               r"(?:ObjectInputStream|XMLDecoder)\s*(?:\(|\.)", (".java",)),
    ModuleSpec("BZ-020", "C# process launch", "dotnet", "Flag Process.Start and shell-enabled ProcessStartInfo.", "high",
               r"(?:Process\s*\.\s*Start\s*\(|new\s+ProcessStartInfo\s*\(|UseShellExecute\s*=\s*true)", (".cs",)),
    ModuleSpec("BZ-021", "C# unsafe serialization", "dotnet", "Flag BinaryFormatter and permissive polymorphic JSON settings.", "high",
               r"(?:BinaryFormatter|NetDataContractSerializer|TypeNameHandling\s*=\s*TypeNameHandling\.All)", (".cs",)),
    ModuleSpec("BZ-022", "Reaper dynamic host effect", "reaper", "Flag dynamic execution or shell-like effects in Reaper source.", "high",
               r"(?i)\b(?:eval|exec|run_shell|system)\s*\(", (".rpr",)),
    ModuleSpec("BZ-023", "OPlague policy escalation", "oplague", "Flag policies that enable network, driver or native loading.", "critical",
               r"(?im)^\s*policy\s+(?:allow_network|allow_driver_install|allow_dll_load)\s+true\b|^\s*policy\s+static_inspection_only\s+false\b|^\s*mode\s+execute\b",
               (".opl", ".oplag")),
    ModuleSpec("BZ-024", "Pytyliki native FFI boundary", "pytyliki", "Flag unsafe buffer/string APIs in native Pytyliki sources.", "high",
               r"\b(?:gets|strcpy|strcat|sprintf|system|popen)\s*\(", (".c", ".h")),
    ModuleSpec("BZ-025", "Privileged workflow trigger", "supply-chain", "Flag privileged PR triggers combined with broad write scope or head checkout.", "high",
               r"(?is)pull_request_target[\s\S]{0,2500}(?:write-all|contents\s*:\s*write|github\.event\.pull_request\.head)"),
    ModuleSpec("BZ-026", "Unpinned workflow action", "supply-chain", "Flag Actions references that are not pinned to a full commit SHA.", "medium",
               r"(?m)^\s*uses:\s*[^#\s]+@(?:v\d+(?:\.\d+)*|main|master|latest)\s*(?:#.*)?$",
               (".yml", ".yaml")),
    ModuleSpec("BZ-027", "Floating dependency version", "supply-chain", "Flag wildcard/latest package versions in package manifests.", "medium",
               r"(?i)(?:['\"](?:version|[a-z0-9_.@/-]+)['\"]\s*:\s*['\"](?:\*|latest|x)['\"]|^\s*[A-Za-z0-9_.-]+\s*==\s*\*)",
               (".json", ".toml", ".yaml", ".yml", ".properties", ".gradle")),
    ModuleSpec("BZ-028", "Dependency lock coverage", "supply-chain", "Detect package manifests without a recognized lockfile."),
    ModuleSpec("BZ-029", "Floating container base", "supply-chain", "Flag Docker FROM images using latest or no explicit digest pin.", "medium",
               r"(?im)^\s*FROM\s+\S+:latest\b"),
    ModuleSpec("BZ-030", "Unverified remote download", "supply-chain", "Flag script downloads without visible checksum verification.", "high",
               r"(?i)\b(?:curl|wget)\b[\s\S]{0,220}(?:https?://|-[sS]L)"),
    ModuleSpec("BZ-031", "Input-to-sink correlation", "correlation", "Correlate untrusted-input markers with process or dynamic execution sinks.", "high"),
    ModuleSpec("BZ-032", "Multi-signal concentration", "correlation", "Escalate files containing several independent high-risk signals.", "high"),
    ModuleSpec("BZ-033", "Exception/report governance", "governance", "Reject expired, wildcard or incomplete exception records."),
)

if len(MODULES) != 33 or len({item.module_id for item in MODULES}) != 33:
    raise RuntimeError("Beelzebul module pack must contain 33 unique module IDs")

_COMPILED = {spec.module_id: re.compile(spec.pattern)
             for spec in MODULES if spec.pattern is not None}
_PLACEHOLDERS = {
    "example", "changeme", "change-me", "placeholder", "your-token",
    "your_key", "your-key", "dummy", "test", "testing", "replace-me",
    "redacted", "none", "null",
}
_BINARY_MAGIC = (
    (b"MZ", "PE", {".exe", ".dll", ".sys", ".ocx"}),
    (b"\x7fELF", "ELF", {".elf", ".so", ".bin", ".o", ".ko"}),
    (b"\xfe\xed\xfa\xce", "Mach-O", {".dylib", ".bin", ".o"}),
    (b"\xce\xfa\xed\xfe", "Mach-O", {".dylib", ".bin", ".o"}),
    (b"\xfe\xed\xfa\xcf", "Mach-O", {".dylib", ".bin", ".o"}),
    (b"\xcf\xfa\xed\xfe", "Mach-O", {".dylib", ".bin", ".o"}),
)


@dataclass(frozen=True, slots=True)
class ScanLimits:
    max_files: int = 5000
    max_depth: int = 48
    max_file_bytes: int = 16 * 1024 * 1024
    max_total_bytes: int = 512 * 1024 * 1024
    max_findings: int = 5000

    def __post_init__(self) -> None:
        values = (self.max_files, self.max_depth, self.max_file_bytes,
                  self.max_total_bytes, self.max_findings)
        if any(value <= 0 for value in values):
            raise ValueError("all Beelzebul scan limits must be positive")
        if self.max_file_bytes > self.max_total_bytes:
            raise ValueError("max_file_bytes cannot exceed max_total_bytes")


@dataclass(frozen=True, slots=True)
class Finding:
    module_id: str
    module: str
    severity: str
    path: str
    line: int
    message: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ScanReport:
    schema: str
    module_pack: str
    module_count: int
    files_scanned: int
    bytes_scanned: int
    files_skipped: int
    read_failures: int
    risk_score: int
    verdict: str
    truncated: bool
    findings: tuple[Finding, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": self.schema,
            "module_pack": self.module_pack,
            "module_count": self.module_count,
            "files_scanned": self.files_scanned,
            "bytes_scanned": self.bytes_scanned,
            "files_skipped": self.files_skipped,
            "read_failures": self.read_failures,
            "risk_score": self.risk_score,
            "verdict": self.verdict,
            "truncated": self.truncated,
            "findings_count": len(self.findings),
            "findings": [item.to_dict() for item in self.findings],
            "limitations": [
                "Static heuristic analysis is evidence for review, not a malware certification.",
                "Scanned files are never executed, modified, deleted, moved or uploaded.",
                "No network access or remote signature feed is used.",
                "Archives are not extracted; kernel, memory and process scanning are not provided.",
            ],
        }


def module_catalog() -> tuple[dict[str, str], ...]:
    return tuple({
        "id": item.module_id, "name": item.name, "area": item.area,
        "severity": item.severity, "description": item.description,
    } for item in MODULES)


def _finding(module_id: str, path: str, line: int, message: str | None = None) -> Finding:
    spec = next(item for item in MODULES if item.module_id == module_id)
    return Finding(module_id, spec.name, spec.severity, path, max(1, line),
                   message or spec.description)


def _binary_kind(sample: bytes) -> tuple[str, set[str]] | None:
    for marker, kind, extensions in _BINARY_MAGIC:
        if sample.startswith(marker):
            return kind, extensions
    return None


def _placeholder(value: str) -> bool:
    normalized = value.strip().strip("'\"").casefold()
    return normalized in _PLACEHOLDERS or normalized.startswith(("$" + "{", "{{", "<", "****"))


def _inspect_text(relative: str, text: str, findings: list[Finding]) -> None:
    suffix = Path(relative).suffix.casefold()
    normalized = text.replace("\r\n", "\n")

    for spec in MODULES:
        pattern = _COMPILED.get(spec.module_id)
        if pattern is None or (spec.suffixes and suffix not in spec.suffixes):
            continue
        for match in pattern.finditer(normalized):
            if spec.module_id == "BZ-008":
                assignment = re.search(r"['\"]([^'\"]{8,})['\"]\s*$", match.group(0))
                if assignment and _placeholder(assignment.group(1)):
                    continue
                message = "Credential-like literal detected; matched value redacted."
            elif spec.module_id == "BZ-030":
                if not re.search(r"sha256sum|sha256\s*[:=]|checksum", normalized, re.I):
                    message = "Remote download exists without a visible checksum verification marker."
                else:
                    continue
            elif spec.module_id == "BZ-026":
                message = "Workflow action reference is tag-based rather than pinned to a full commit SHA."
            else:
                message = spec.description
            line = normalized.count("\n", 0, match.start()) + 1
            findings.append(_finding(spec.module_id, relative, line, message))

    if suffix in {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".cs", ".c", ".h", ".cpp", ".rpr", ".opl", ".oplag"}:
        lowered = normalized.casefold()
        source_markers = ("request", "input(", "argv", "query", "body", "remote")
        sink_markers = ("eval(", "exec(", "process.start(", "runtime.getruntime", "subprocess.run(", "system(")
        if any(token in lowered for token in source_markers) and any(token in lowered for token in sink_markers):
            findings.append(_finding("BZ-031", relative, 1,
                                     "Untrusted-input markers and an execution sink occur in the same source file."))

    if Path(relative).name.casefold() == "dockerfile" and re.search(r"(?im)^\s*FROM\s+\S+:latest\b", normalized):
        findings.append(_finding("BZ-029", relative, 1, "Container base image uses a floating latest tag."))


def _lockfile_findings(paths: set[str], findings: list[Finding]) -> None:
    lower = {item.casefold() for item in paths}
    for manifest in sorted(item for item in paths if Path(item).name.casefold() == "package.json"):
        parent = str(Path(manifest).parent).replace("\\", "/")
        parent = "" if parent == "." else parent.rstrip("/")
        locks = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock")
        if not any((f"{parent}/{lock}" if parent else lock) in lower for lock in locks):
            findings.append(_finding("BZ-028", manifest, 1, "package.json has no adjacent npm/pnpm/yarn/bun lockfile."))


def _validate_exceptions(root: Path, findings: list[Finding]) -> None:
    path = root / ".beelzebul" / "exceptions.v1.json"
    if not path.exists():
        return
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 1024 * 1024:
        findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", 1,
                                 "Exception register must be a regular file below 1 MiB."))
        return
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", 1,
                                 "Exception register is not valid UTF-8 JSON."))
        return
    entries = payload.get("exceptions", []) if isinstance(payload, dict) else None
    if not isinstance(entries, list):
        findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", 1,
                                 "Exception register must contain an exceptions array."))
        return
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", index, "Exception entry must be an object."))
            continue
        required = ("rule_id", "path", "reason", "owner", "expires_at")
        if any(not isinstance(entry.get(key), str) or not entry[key].strip() for key in required):
            findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", index,
                                     "Exception requires rule_id, exact path, reason, owner and expires_at."))
            continue
        target = Path(entry["path"])
        if target.is_absolute() or ".." in target.parts or any(char in entry["path"] for char in "*?[]"):
            findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", index,
                                     "Exception path must be exact, relative and traversal-free."))
            continue
        try:
            expiry = date.fromisoformat(entry["expires_at"][:10])
        except ValueError:
            findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", index,
                                     "Exception expiry must begin with ISO date YYYY-MM-DD."))
            continue
        if expiry < date.today():
            findings.append(_finding("BZ-033", ".beelzebul/exceptions.v1.json", index,
                                     "Expired exception detected; expired suppressions are not applied."))


def _read_evidence(path: Path, max_bytes: int) -> tuple[str, bytes, bool, int]:
    digest = hashlib.sha256()
    sample = bytearray()
    tail = b""
    eicar_found = False
    total = 0
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb", closefd=True) as stream:
        metadata = os.fstat(stream.fileno())
        if not stat.S_ISREG(metadata.st_mode):
            raise OSError("not a regular file")
        if metadata.st_size > max_bytes:
            raise OverflowError("file exceeds configured limit")
        while True:
            chunk = stream.read(CHUNK_BYTES)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise OverflowError("file grew beyond configured limit during scan")
            digest.update(chunk)
            if len(sample) < MAX_TEXT_SAMPLE:
                sample.extend(chunk[:MAX_TEXT_SAMPLE - len(sample)])
            combined = tail + chunk
            if not eicar_found and EICAR in combined:
                eicar_found = True
            tail = combined[-(len(EICAR) - 1):]
    return digest.hexdigest(), bytes(sample), eicar_found, total


def _walk(root: Path, limits: ScanLimits) -> Iterable[Path]:
    for current, dirs, files in os.walk(root, followlinks=False):
        current_path = Path(current)
        depth = len(current_path.relative_to(root).parts)
        if depth >= limits.max_depth:
            dirs[:] = []
        else:
            dirs[:] = sorted(name for name in dirs
                             if name not in IGNORED_DIRS and not (current_path / name).is_symlink())
        for name in sorted(files):
            candidate = current_path / name
            if not candidate.is_symlink():
                yield candidate


def scan_repository(root: str | Path, *, limits: ScanLimits | None = None,
                    signatures: Iterable[str] = ()) -> ScanReport:
    limits = limits or ScanLimits()
    root_path = Path(root).expanduser()
    if root_path.is_symlink() or not root_path.is_dir():
        raise ValueError("scan root must be an existing directory, not a symbolic link")
    root_path = root_path.resolve(strict=True)
    signature_set = {value.strip().casefold() for value in signatures
                     if re.fullmatch(r"[0-9a-fA-F]{64}", value.strip())}
    findings: list[Finding] = []
    files_scanned = bytes_scanned = files_skipped = read_failures = 0
    truncated = False
    paths: set[str] = set()

    for candidate in _walk(root_path, limits):
        if files_scanned + files_skipped + read_failures >= limits.max_files:
            truncated = True
            break
        relative = candidate.relative_to(root_path).as_posix()
        try:
            metadata = candidate.lstat()
            if not stat.S_ISREG(metadata.st_mode) or stat.S_ISLNK(metadata.st_mode):
                files_skipped += 1
                continue
            if metadata.st_size > limits.max_file_bytes:
                files_skipped += 1
                continue
            if bytes_scanned + metadata.st_size > limits.max_total_bytes:
                files_skipped += 1
                truncated = True
                break
            digest, sample, eicar, actual_bytes = _read_evidence(candidate, limits.max_file_bytes)
            files_scanned += 1
            bytes_scanned += actual_bytes
            paths.add(relative)
        except OverflowError:
            files_skipped += 1
            continue
        except OSError:
            read_failures += 1
            continue

        if eicar:
            findings.append(_finding("BZ-005", relative, 1, "EICAR antivirus test string detected; this is a harmless test artifact."))
        if digest.casefold() in signature_set:
            findings.append(_finding("BZ-004", relative, 1, "SHA-256 matched a caller-supplied local indicator; verify feed provenance."))
        binary = _binary_kind(sample[:16])
        if binary and Path(relative).suffix.casefold() not in binary[1]:
            findings.append(_finding("BZ-006", relative, 1, f"{binary[0]} binary magic is stored with an unexpected file extension."))

        suffix = Path(relative).suffix.casefold()
        is_text = suffix in TEXT_SUFFIXES or Path(relative).name.casefold() in {"dockerfile", "makefile"}
        if is_text and b"\x00" not in sample:
            try:
                decoded = sample.decode("utf-8")
            except UnicodeDecodeError:
                decoded = ""
            if decoded:
                _inspect_text(relative, decoded, findings)
        if len(findings) >= limits.max_findings:
            truncated = True
            findings = findings[:limits.max_findings]
            break

    _lockfile_findings(paths, findings)
    _validate_exceptions(root_path, findings)

    per_path: dict[str, set[str]] = {}
    for item in findings:
        per_path.setdefault(item.path, set()).add(item.module_id)
    for relative, module_ids in sorted(per_path.items()):
        if len(module_ids) >= 4:
            findings.append(_finding("BZ-032", relative, 1, "Four or more independent Beelzebul modules reported this file."))

    unique: dict[tuple[str, str, int], Finding] = {}
    for item in findings:
        unique[(item.module_id, item.path, item.line)] = item
    ordered = tuple(sorted(unique.values(), key=lambda item: (item.path, item.module_id, item.line, item.message)))
    if len(ordered) > limits.max_findings:
        ordered = ordered[:limits.max_findings]
        truncated = True
    risk_score = min(100, sum(SEVERITY_WEIGHT.get(item.severity, 0) for item in ordered))
    verdict = "blocked" if any(item.severity in {"critical", "high"} for item in ordered) else ("review" if ordered else "clean")
    return ScanReport(SCHEMA, MODULE_PACK, len(MODULES), files_scanned, bytes_scanned,
                      files_skipped, read_failures, risk_score, verdict, truncated, ordered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Beelzebul 33-module read-only polyglot scanner")
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, help="write JSON report to this explicit path")
    parser.add_argument("--signature", action="append", default=[], help="local SHA-256 indicator")
    parser.add_argument("--strict", action="store_true", help="return non-zero for critical/high findings")
    args = parser.parse_args(argv)
    try:
        report = scan_repository(args.root, signatures=args.signature)
        payload = json.dumps(report.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(payload, encoding="utf-8")
        else:
            sys.stdout.write(payload)
        return 1 if args.strict and report.verdict == "blocked" else 0
    except (OSError, ValueError) as error:
        print(f"BEELZEBUL-33-E001: {type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
