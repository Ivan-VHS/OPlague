"""Explicit, plan-bound Windows driver install/update adapter.

Inspection and planning stay read-only. This module delegates the actual
package-store operation to the fixed Windows System32 pnputil.exe executable.
It never runs a package installer, shell command, script, or DLL.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from tools.dry_run import check_plan_freshness

_TIMEOUT_SECONDS = 180
_MAX_OUTPUT_CHARS = 16_384
_SUPPORTED_OPERATIONS = {"install", "update"}


class DriverApplyError(ValueError):
    """A driver operation failed a required safety precondition."""


def _plan_digest(plan: Mapping[str, Any]) -> str:
    unsigned = {key: value for key, value in plan.items() if key != "plan_sha256"}
    try:
        encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as error:
        raise DriverApplyError(f"plan is not finite JSON: {error}") from error
    return hashlib.sha256(encoded).hexdigest()


def _reject_symlink_chain(path: Path) -> None:
    absolute = Path(os.path.abspath(os.fspath(path)))
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise DriverApplyError(f"symbolic links are not accepted: {current}")


def _resolve_file(value: str | os.PathLike[str], label: str) -> Path:
    path = Path(value).expanduser()
    _reject_symlink_chain(path)
    try:
        resolved = path.resolve(strict=True)
    except OSError as error:
        raise DriverApplyError(f"{label} cannot be resolved: {error}") from error
    if not resolved.is_file():
        raise DriverApplyError(f"{label} must be an existing regular file")
    return resolved


def _resolve_directory(value: str | os.PathLike[str], label: str) -> Path:
    path = Path(value).expanduser()
    _reject_symlink_chain(path)
    try:
        resolved = path.resolve(strict=True)
    except OSError as error:
        raise DriverApplyError(f"{label} cannot be resolved: {error}") from error
    if not resolved.is_dir():
        raise DriverApplyError(f"{label} must be an existing directory")
    return resolved


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_administrator() -> bool:
    if os.name != "nt":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())  # type: ignore[attr-defined]
    except (AttributeError, OSError):
        return False


def _system_pnputil() -> Path:
    windir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if not windir:
        raise DriverApplyError("WINDIR is not available")
    system32 = (Path(windir) / "System32").resolve(strict=True)
    candidate = system32 / "pnputil.exe"
    _reject_symlink_chain(candidate)
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        raise DriverApplyError(f"system pnputil.exe is unavailable: {error}") from error
    if resolved.parent != system32 or resolved.name.casefold() != "pnputil.exe" or not resolved.is_file():
        raise DriverApplyError("pnputil.exe did not resolve to the fixed Windows System32 location")
    return resolved


def apply_driver_plan(
    plan: Mapping[str, Any],
    *,
    package_path: str | os.PathLike[str],
    package_root: str | os.PathLike[str],
    inf_path: str | os.PathLike[str],
    current_device_instance_ids: Iterable[str],
    confirmation: str,
    current_inventory_revision: str | int | None = None,
    is_windows: bool | None = None,
    is_admin: bool | None = None,
    process_runner: Callable[..., Any] = subprocess.run,
) -> dict[str, Any]:
    """Apply a reviewed plan after revalidating package, device and operator intent.

    confirmation must be exactly INSTALL DRIVER <plan_sha256> or UPDATE DRIVER
    <plan_sha256>. Device IDs must come from a fresh local PnP query.
    """
    if not isinstance(plan, Mapping) or plan.get("schema") != "oplage.driver-operation-plan.v1":
        raise DriverApplyError("unsupported driver operation plan")
    digest = plan.get("plan_sha256")
    if not isinstance(digest, str) or digest != _plan_digest(plan):
        raise DriverApplyError("plan digest is invalid or the plan was modified")
    if plan.get("status") != "ready-for-review":
        raise DriverApplyError("only ready-for-review plans can be applied")
    if (plan.get("will_modify_system") is not False
            or plan.get("execution_supported") is not True
            or plan.get("execution_performed") is not False
            or plan.get("execution_mode") != "explicit-approval-only"):
        raise DriverApplyError("plan is not eligible for explicit-approval execution")

    operation = plan.get("operation")
    if operation not in _SUPPORTED_OPERATIONS:
        raise DriverApplyError("only install and update are executable; rollback remains plan-only")
    target = plan.get("target")
    preconditions = plan.get("preconditions")
    security = plan.get("security_evidence")
    match = plan.get("compatibility_evidence")
    if not all(isinstance(value, Mapping) for value in (target, preconditions, security, match)):
        raise DriverApplyError("plan is missing target, precondition or evidence fields")
    if security.get("audit_status") != "passed" or security.get("signature_status") != "trusted":
        raise DriverApplyError("a passed package audit and trusted signature evidence are required")
    if match.get("matched") is not True or match.get("match_type") != "hardware-id":
        raise DriverApplyError("only an exact Hardware ID match is eligible for installation")
    if plan.get("blockers") != [] or plan.get("warnings") != []:
        raise DriverApplyError("plans with blockers or review warnings cannot be applied")

    required_confirmation = f"{operation.upper()} DRIVER {digest}"
    if not isinstance(confirmation, str) or confirmation.strip() != required_confirmation:
        raise DriverApplyError(f"explicit confirmation must exactly equal: {required_confirmation}")

    package = _resolve_file(package_path, "package_path")
    root = _resolve_directory(package_root, "package_root")
    inf = _resolve_file(inf_path, "inf_path")
    if inf.suffix.casefold() != ".inf":
        raise DriverApplyError("inf_path must identify an INF file")
    try:
        inf.relative_to(root)
    except ValueError as error:
        raise DriverApplyError("selected INF must be inside the approved extracted package root") from error

    target_id = target.get("device_instance_id")
    if not isinstance(target_id, str) or not target_id.strip():
        raise DriverApplyError("plan has no target device instance ID")
    freshness = check_plan_freshness(
        plan,
        current_package_sha256=_sha256(package),
        current_device_instance_id=target_id,
        current_inventory_revision=current_inventory_revision,
    )
    if not freshness["fresh"]:
        raise DriverApplyError("operation plan is stale: " + "; ".join(freshness["reasons"]))

    if isinstance(current_device_instance_ids, (str, bytes)):
        raise DriverApplyError("current_device_instance_ids must be a sequence of PnP instance IDs")
    current_ids = {item.casefold() for item in current_device_instance_ids
                   if isinstance(item, str) and item.strip()}
    if target_id.casefold() not in current_ids:
        raise DriverApplyError("target device is no longer present in the current PnP inventory")

    windows = os.name == "nt" if is_windows is None else is_windows
    elevated = _is_administrator() if is_admin is None else is_admin
    if not windows:
        raise DriverApplyError("driver installation is supported only on Windows")
    if not elevated:
        raise DriverApplyError("administrator elevation is required")

    argv = [str(_system_pnputil()), "/add-driver", str(inf), "/install"]
    try:
        completed = process_runner(
            argv, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=_TIMEOUT_SECONDS, check=False, shell=False,
        )
    except subprocess.TimeoutExpired as error:
        raise DriverApplyError(f"pnputil timed out after {_TIMEOUT_SECONDS} seconds") from error
    except OSError as error:
        raise DriverApplyError(f"could not start system pnputil.exe: {error}") from error

    stdout = str(getattr(completed, "stdout", "") or "")[:_MAX_OUTPUT_CHARS]
    stderr = str(getattr(completed, "stderr", "") or "")[:_MAX_OUTPUT_CHARS]
    return {
        "schema": "oplage.driver-apply-result.v1",
        "status": "applied" if completed.returncode == 0 else "failed",
        "executed": True,
        "operation": operation,
        "plan_sha256": digest,
        "device_instance_id": target_id,
        "return_code": int(completed.returncode),
        "stdout": stdout,
        "stderr": stderr,
        "policy": {
            "tool": "Windows System32 pnputil.exe",
            "shell": False,
            "package_payload_executed": False,
            "firmware_modified": False,
            "rollback_supported": False,
            "windows_driver_policy_is_final_gate": True,
        },
    }
