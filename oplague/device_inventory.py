"""Read-only local Windows Plug and Play inventory adapters."""
from __future__ import annotations

import json
import os
import subprocess
from typing import Any

def list_pnp_devices(timeout_seconds: int = 30) -> list[dict[str, str]]:
    """Read local Plug and Play data through a fixed Windows CIM query."""
    if os.name != "nt":
        raise RuntimeError("Hardware inventory is currently available only on Windows")
    command = ("$ErrorActionPreference = 'Stop'; "
      "$devices = @(Get-CimInstance -ClassName Win32_PnPEntity | "
      "Select-Object Name, Status, Manufacturer, PNPDeviceID); "
      "ConvertTo-Json -InputObject $devices -Depth 3 -Compress")
    result = subprocess.run(
      ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
      capture_output=True, text=True, encoding="utf-8", errors="replace",
      timeout=timeout_seconds, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Windows device query failed")
    output = result.stdout.strip().lstrip("\ufeff")
    if not output:
        return []
    payload = json.loads(output)
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list):
        raise RuntimeError("Unexpected device inventory response")
    return [{
      "name": str(row.get("Name") or "Unknown device"),
      "status": str(row.get("Status") or "Unknown"),
      "manufacturer": str(row.get("Manufacturer") or ""),
      "pnp_id": str(row.get("PNPDeviceID") or ""),
    } for row in payload if isinstance(row, dict)]

def _driver_records_from_report(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Turn inspected INF model declarations into candidate-only driver records."""
    items = []
    if report.get("format") == "INF":
        items.append((report.get("file_name", "driver.inf"), report.get("compatibility", {})))
    else:
        for inf in report.get("inf_files", []):
            if isinstance(inf, dict):
                items.append((inf.get("file", "driver.inf"), inf.get("compatibility", {})))
    records = []
    for filename, compatibility in items:
        if not isinstance(compatibility, dict):
            continue
        ids = compatibility.get("hardware_ids", [])
        if not ids:
            continue
        digest = str(report.get("sha256", "unknown"))
        records.append({
            "driver_id": f"{digest[:16]}:{filename}",
            "package_name": str(report.get("file_name", filename)),
            "package_sha256": digest,
            "hardware_ids": ids,
            "architectures": compatibility.get("architectures", ["unspecified"]),
        })
    return records
