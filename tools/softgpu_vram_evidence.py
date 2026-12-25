"""Validate a measured Pytyliki sparse virtual-VRAM report (read-only)."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MAX_REPORT_BYTES = 64 * 1024
MAX_LOGICAL_BYTES = 32 * 1024 * 1024 * 1024
PAGE_BYTES = 64 * 1024
MAX_ALLOCATIONS = 4096
EXPECTED_FIELDS = {
    "schema", "provider", "backend", "backing", "logical_capacity_bytes",
    "reserved_bytes", "committed_host_bytes", "host_budget_bytes",
    "system_memory_backed_bytes", "dedicated_vram_bytes", "disk_backed_bytes",
    "page_size_bytes", "allocation_count", "physical_device_present",
    "hardware_accelerated", "host_memory_pinned", "controls_performed",
}

class ReportError(ValueError):
    """Raised for malformed reports or unsupported hardware claims."""

def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ReportError(f"duplicate JSON field: {key}")
        result[key] = value
    return result

def validate_report(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ReportError("report root must be an object")
    if set(payload) != EXPECTED_FIELDS:
        missing = sorted(EXPECTED_FIELDS - set(payload))
        extra = sorted(set(payload) - EXPECTED_FIELDS)
        raise ReportError(f"report fields mismatch (missing={missing}, extra={extra})")
    constants = {
        "schema": "pytyliki.softgpu-vram-report.v1",
        "provider": "pytyliki-softgpu-vram",
        "backend": "cpu-paged",
        "backing": "pageable_system_memory",
        "page_size_bytes": PAGE_BYTES,
    }
    for field, expected in constants.items():
        if payload[field] != expected:
            raise ReportError(f"unsupported {field}")

    def integer(name: str, minimum: int, maximum: int) -> int:
        value = payload[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ReportError(f"{name} must be an integer")
        if not minimum <= value <= maximum:
            raise ReportError(f"{name} is outside the supported range")
        return value

    logical = integer("logical_capacity_bytes", PAGE_BYTES, MAX_LOGICAL_BYTES)
    reserved = integer("reserved_bytes", 0, logical)
    committed = integer("committed_host_bytes", 0, MAX_LOGICAL_BYTES)
    budget = integer("host_budget_bytes", PAGE_BYTES, logical)
    host_backed = integer("system_memory_backed_bytes", 0, MAX_LOGICAL_BYTES)
    integer("dedicated_vram_bytes", 0, 0)
    integer("disk_backed_bytes", 0, 0)
    integer("allocation_count", 0, MAX_ALLOCATIONS)

    if logical % PAGE_BYTES or reserved % PAGE_BYTES or committed % PAGE_BYTES:
        raise ReportError("logical, reserved and committed byte counts must be page-aligned")
    if committed > budget:
        raise ReportError("committed host pages exceed the configured host budget")
    if committed > reserved:
        raise ReportError("committed host pages cannot exceed reserved virtual pages")
    if host_backed != committed:
        raise ReportError("system-memory backing must equal committed host bytes")
    for field in ("physical_device_present", "hardware_accelerated",
                  "host_memory_pinned", "controls_performed"):
        if payload[field] is not False:
            raise ReportError(f"{field} must be false for the CPU-only provider")
    return payload

def inspect_report_bytes(raw: bytes) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw:
        raise ReportError("input report is empty")
    if len(raw) > MAX_REPORT_BYTES:
        raise ReportError("input report exceeds 64 KiB")
    try:
        parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicate_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ReportError(f"invalid UTF-8 JSON: {exc}") from exc
    report = validate_report(parsed)
    return {
        "schema": "oplage.software-gpu-vram-evidence.v1",
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {
            "provider": "pytyliki-softgpu-vram",
            "mode": "read_only",
            "trust": "untrusted_local_report",
        },
        "available": True,
        "verification": "schema_bounds_and_accounting_only",
        "source_report_sha256": hashlib.sha256(raw).hexdigest(),
        "logical_capacity_bytes": report["logical_capacity_bytes"],
        "reserved_bytes": report["reserved_bytes"],
        "committed_host_bytes": report["committed_host_bytes"],
        "host_budget_bytes": report["host_budget_bytes"],
        "system_memory_backed_bytes": report["system_memory_backed_bytes"],
        "dedicated_vram_bytes": 0,
        "disk_backed_bytes": 0,
        "page_size_bytes": report["page_size_bytes"],
        "allocation_count": report["allocation_count"],
        "physical_device_present": False,
        "hardware_accelerated": False,
        "host_memory_pinned": False,
        "controls_performed": False,
        "limitations": [
            "32 GiB is sparse software resource-pool capacity, not an OS GPUVA or physical VRAM",
            "committed pages use pageable system memory and may be swapped by the operating system",
            "dedicated_vram_bytes is zero until a verified physical GPU provider reports real VRAM",
            "the report does not attest performance, pinning, drivers, or publisher identity"
        ]
    }

def write_json_atomic(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Pytyliki virtual-VRAM accounting (read-only).")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        evidence = inspect_report_bytes(args.input.read_bytes())
        write_json_atomic(args.output, evidence)
    except (OSError, ReportError) as exc:
        print(f"softgpu-vram-evidence: error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "schema": evidence["schema"],
        "logical_capacity_bytes": evidence["logical_capacity_bytes"],
        "committed_host_bytes": evidence["committed_host_bytes"],
        "dedicated_vram_bytes": evidence["dedicated_vram_bytes"],
        "hardware_accelerated": evidence["hardware_accelerated"],
        "verification": evidence["verification"],
        "output": str(args.output)
    }, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
