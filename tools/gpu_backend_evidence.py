"""Validate a Pytyliki native GPU provider inventory as read-only evidence."""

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
MAX_COUNTER = (1 << 63) - 1
EXPECTED_FIELDS = {
    "schema", "provider", "cpu_backend", "cpu_simd_feature_bits",
    "logical_processors", "recommended_workers", "cpu_memory_budget_bytes",
    "vulkan_compiled", "vulkan_available", "vulkan_hardware_accelerated",
    "vulkan_device_type", "vulkan_device_name", "vulkan_device_local_heap_bytes",
    "cuda_driver_compiled", "cuda_driver_available", "cuda_driver_device_name",
    "cuda_driver_device_memory_bytes", "d3d12_compiled", "d3d12_available",
    "d3d12_hardware_accelerated", "d3d12_warp_software_adapter",
    "d3d12_adapter_name", "d3d12_local_memory_budget_bytes",
    "d3d12_local_memory_usage_bytes", "native_provider_count",
    "hardware_provider_count", "software_provider_count", "controls_performed",
}


class ReportError(ValueError):
    """Raised when the submitted provider inventory violates its contract."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ReportError(f"duplicate JSON field: {key}")
        value[key] = item
    return value


def _boolean(report: dict[str, Any], field: str) -> bool:
    value = report[field]
    if not isinstance(value, bool):
        raise ReportError(f"{field} must be a boolean")
    return value


def _integer(report: dict[str, Any], field: str, minimum: int = 0,
             maximum: int = MAX_COUNTER) -> int:
    value = report[field]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ReportError(f"{field} must be an integer")
    if not minimum <= value <= maximum:
        raise ReportError(f"{field} is outside the supported range")
    return value


def _text(report: dict[str, Any], field: str, maximum: int = 256) -> str:
    value = report[field]
    if not isinstance(value, str) or len(value) > maximum:
        raise ReportError(f"{field} must be a string of at most {maximum} characters")
    return value


def validate_report(report: Any) -> dict[str, Any]:
    if not isinstance(report, dict):
        raise ReportError("report root must be an object")
    if set(report) != EXPECTED_FIELDS:
        missing = sorted(EXPECTED_FIELDS - set(report))
        extra = sorted(set(report) - EXPECTED_FIELDS)
        raise ReportError(f"report fields mismatch (missing={missing}, extra={extra})")

    if report["schema"] != "pytyliki.gpu-backend-inventory.v1":
        raise ReportError("unsupported inventory schema")
    if report["provider"] != "pytyliki-gpu-probe":
        raise ReportError("unsupported report provider")
    if report["cpu_backend"] != "cpu-simd-parallel":
        raise ReportError("unsupported CPU backend")

    simd_bits = _integer(report, "cpu_simd_feature_bits", 0, 7)
    logical = _integer(report, "logical_processors", 1, 4096)
    workers = _integer(report, "recommended_workers", 1, 32)
    _integer(report, "cpu_memory_budget_bytes", 1, MAX_COUNTER)
    if workers > logical:
        raise ReportError("recommended_workers cannot exceed logical_processors")

    vulkan_compiled = _boolean(report, "vulkan_compiled")
    vulkan_available = _boolean(report, "vulkan_available")
    vulkan_hardware = _boolean(report, "vulkan_hardware_accelerated")
    vulkan_type = _text(report, "vulkan_device_type", 32)
    vulkan_name = _text(report, "vulkan_device_name")
    vulkan_memory = _integer(report, "vulkan_device_local_heap_bytes")
    if vulkan_available and not vulkan_compiled:
        raise ReportError("Vulkan cannot be available when it was not compiled")
    if vulkan_available:
        if vulkan_name == "" or vulkan_type not in {
            "integrated_gpu", "discrete_gpu", "virtual_gpu", "cpu_software", "other"
        }:
            raise ReportError("Vulkan device identity is incomplete")
        if vulkan_type in {"cpu_software", "other"} and vulkan_hardware:
            raise ReportError("Vulkan software/unknown device cannot claim hardware acceleration")
        if vulkan_type in {"integrated_gpu", "discrete_gpu"} and not vulkan_hardware:
            raise ReportError("Vulkan integrated/discrete device must be marked hardware accelerated")
    else:
        if (vulkan_hardware or vulkan_memory != 0 or vulkan_name != "" or
                vulkan_type != "unavailable"):
            raise ReportError("unavailable Vulkan provider must not publish device values")

    cuda_compiled = _boolean(report, "cuda_driver_compiled")
    cuda_available = _boolean(report, "cuda_driver_available")
    cuda_name = _text(report, "cuda_driver_device_name")
    cuda_memory = _integer(report, "cuda_driver_device_memory_bytes")
    if cuda_available and not cuda_compiled:
        raise ReportError("CUDA cannot be available when it was not compiled")
    if cuda_available:
        if cuda_name == "" or cuda_memory == 0:
            raise ReportError("CUDA device identity or memory size is missing")
    elif cuda_name != "" or cuda_memory != 0:
        raise ReportError("unavailable CUDA provider must not publish device values")

    d3d_compiled = _boolean(report, "d3d12_compiled")
    d3d_available = _boolean(report, "d3d12_available")
    d3d_hardware = _boolean(report, "d3d12_hardware_accelerated")
    d3d_warp = _boolean(report, "d3d12_warp_software_adapter")
    d3d_name = _text(report, "d3d12_adapter_name")
    d3d_budget = _integer(report, "d3d12_local_memory_budget_bytes")
    d3d_usage = _integer(report, "d3d12_local_memory_usage_bytes")
    if d3d_available and not d3d_compiled:
        raise ReportError("Direct3D 12 cannot be available when it was not compiled")
    if d3d_available:
        if d3d_name == "":
            raise ReportError("Direct3D 12 adapter name is missing")
        if d3d_warp and d3d_hardware:
            raise ReportError("WARP must not be marked as hardware accelerated")
        if not d3d_warp and not d3d_hardware:
            raise ReportError("a software Direct3D adapter must be identified as WARP")
    elif d3d_hardware or d3d_warp or d3d_name != "" or d3d_budget != 0 or d3d_usage != 0:
        raise ReportError("unavailable Direct3D 12 provider must not publish device values")

    native_count = _integer(report, "native_provider_count", 0, 3)
    hardware_count = _integer(report, "hardware_provider_count", 0, 3)
    software_count = _integer(report, "software_provider_count", 1, 4)
    actual_native = int(vulkan_available) + int(cuda_available) + int(d3d_available)
    actual_hardware = (
        int(vulkan_available and vulkan_hardware)
        + int(cuda_available)
        + int(d3d_available and d3d_hardware)
    )
    actual_software = 1 + int(vulkan_available and not vulkan_hardware) + int(d3d_available and not d3d_hardware)
    if native_count != actual_native:
        raise ReportError("native_provider_count does not match provider availability")
    if hardware_count != actual_hardware:
        raise ReportError("hardware_provider_count does not match provider flags")
    if software_count != actual_software:
        raise ReportError("software_provider_count does not match CPU/Vulkan/WARP provider flags")
    if _boolean(report, "controls_performed") is not False:
        raise ReportError("GPU inventory probe must declare controls_performed=false")

    return report


def inspect_report_bytes(raw: bytes) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw:
        raise ReportError("input report is empty")
    if len(raw) > MAX_REPORT_BYTES:
        raise ReportError("input report exceeds 64 KiB")
    try:
        report = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_object,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ReportError(f"invalid UTF-8 JSON: {exc}") from exc
    validated = validate_report(report)
    return {
        "schema": "oplage.gpu-backend-evidence.v1",
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {
            "provider": "pytyliki-gpu-probe",
            "mode": "read_only",
            "trust": "untrusted_local_report",
        },
        "verification": "schema_bounds_and_provider_consistency",
        "source_report_sha256": hashlib.sha256(raw).hexdigest(),
        "cpu_backend": validated["cpu_backend"],
        "cpu_simd_feature_bits": validated["cpu_simd_feature_bits"],
        "logical_processors": validated["logical_processors"],
        "recommended_workers": validated["recommended_workers"],
        "native_provider_count": validated["native_provider_count"],
        "hardware_provider_count": validated["hardware_provider_count"],
        "software_provider_count": validated["software_provider_count"],
        "vulkan_available": validated["vulkan_available"],
        "vulkan_hardware_accelerated": validated["vulkan_hardware_accelerated"],
        "vulkan_device_type": validated["vulkan_device_type"],
        "cuda_driver_available": validated["cuda_driver_available"],
        "d3d12_available": validated["d3d12_available"],
        "d3d12_hardware_accelerated": validated["d3d12_hardware_accelerated"],
        "d3d12_warp_software_adapter": validated["d3d12_warp_software_adapter"],
        "controls_performed": False,
        "limitations": [
            "local inventory is not publisher attestation",
            "device heap size is not a guaranteed free-memory budget",
            "API availability does not certify graphics or compute pipeline conformance",
            "no driver installation, device tuning or system mutation was performed",
        ],
    }


def _write_json_atomic(path: Path, evidence: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_text(
            json.dumps(evidence, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate Pytyliki's read-only GPU provider inventory."
    )
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        evidence = inspect_report_bytes(args.input.read_bytes())
        _write_json_atomic(args.output, evidence)
    except (OSError, ReportError) as exc:
        print(f"gpu-backend-evidence: error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "schema": evidence["schema"],
        "native_provider_count": evidence["native_provider_count"],
        "hardware_provider_count": evidence["hardware_provider_count"],
        "software_provider_count": evidence["software_provider_count"],
        "source_report_sha256": evidence["source_report_sha256"],
        "output": str(args.output),
        "controls_performed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
