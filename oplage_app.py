"""OPlague read-only Windows desktop workbench."""
from __future__ import annotations
import hashlib
import json
import os
import platform
import queue
import re
import subprocess
import threading
import tkinter as tk
import zipfile
from pathlib import Path, PurePosixPath
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from ui_theme import apply_ui_theme
from typing import Any
from tools.ui_theme import apply_theme, set_dpi_awareness, toggle_theme

from tools.report_composer import compose_inspection_reports
from tools.inspection_batch import inspect_batch
from tools.metric_analysis import analyze_device_profiles
from tools.architecture_profiles import current_host_architecture, detect_inf_target_architectures, evaluate_driver_targets
from tools.device_graph import extract_inf_compatibility, build_dry_run_plan
from ui_motion import MotionController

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

def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def _inf(data: bytes, label: str) -> dict[str, str]:
    if len(data) > MAX_INF_BYTES:
        raise ValueError(f"INF file is too large to inspect: {label}")
    return parse_inf_text(_decode_inf(data))

def _safe_archive_name(name: str) -> None:
    normalized = name.replace("\\", "/")
    parsed = PurePosixPath(normalized)
    if parsed.is_absolute() or ".." in parsed.parts or "\x00" in normalized or re.match(r"^[A-Za-z]:", normalized):
        raise ValueError(f"Unsafe archive path detected: {name}")

def inspect_package(filename: str | Path) -> dict[str, Any]:
    """Inspect INF or ZIP metadata without extracting or executing driver content."""
    path = Path(filename).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Package file not found: {path}")
    size = path.stat().st_size
    if size > MAX_PACKAGE_BYTES:
        raise ValueError("Package exceeds the 512 MiB inspection limit")
    suffix = path.suffix.casefold()
    report: dict[str, Any] = {
        "file_name": path.name, "path": str(path.resolve()), "size_bytes": size,
        "sha256": _hash_file(path), "format": suffix.lstrip(".").upper(),
    }
    if suffix == ".inf":
        raw_inf = path.read_bytes()
        report["inf_metadata"] = _inf(raw_inf, path.name)
        report["compatibility"] = extract_inf_compatibility(_decode_inf(raw_inf))
        report["inf_evidence"] = parse_inf_document(_decode_inf(raw_inf))
        targets = detect_inf_target_architectures(_decode_inf(raw_inf))
        report["architecture_targets"] = targets
        report["target_analysis"] = evaluate_driver_targets(current_host_architecture() or "unknown", targets)
        return report
    if suffix != ".zip":
        raise ValueError("Supported package formats are .inf and .zip")
    try:
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ARCHIVE_ENTRIES:
                raise ValueError("Archive contains more than 10,000 entries")
            expanded, inf_files = 0, []
            for entry in entries:
                _safe_archive_name(entry.filename)
                if entry.is_dir():
                    continue
                expanded += entry.file_size
                if expanded > MAX_EXPANDED_BYTES:
                    raise ValueError("Archive exceeds the expanded-size inspection limit")
                if entry.file_size and not entry.compress_size:
                    raise ValueError(f"Suspicious compressed entry: {entry.filename}")
                if entry.compress_size and entry.file_size / entry.compress_size > MAX_COMPRESSION_RATIO:
                    raise ValueError(f"Suspicious compression ratio: {entry.filename}")
                if entry.filename.casefold().endswith(".inf"):
                    if entry.file_size > MAX_INF_BYTES:
                        raise ValueError(f"INF file is too large to inspect: {entry.filename}")
                    raw_inf = archive.read(entry)
                    inf_files.append({
                        "file": entry.filename,
                        "metadata": _inf(raw_inf, entry.filename),
                        "compatibility": extract_inf_compatibility(_decode_inf(raw_inf)),
                        "inf_evidence": parse_inf_document(_decode_inf(raw_inf)),
                    })
            report.update({
                "entry_count": len(entries), "expanded_size_bytes": expanded,
                "inf_files": inf_files,
                "catalog_files": [item.filename for item in entries if not item.is_dir() and item.filename.casefold().endswith(".cat")],
                "inspection": "Metadata-only; contents were not extracted or executed",
            })
            return report
    except zipfile.BadZipFile as error:
        raise ValueError(f"Invalid ZIP archive: {error}") from error

def list_pnp_devices(timeout_seconds: int = 45) -> list[dict[str, Any]]:
    """Read expanded local Plug and Play properties through the shared adapter."""
    return query_windows_pnp_devices(timeout_seconds)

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

class OPlagueApp(tk.Tk):
    def __init__(self) -> None:
        set_dpi_awareness()
        super().__init__()
        self._device_queue: queue.Queue[tuple[list[dict[str, Any]] | None, str | None]] = queue.Queue()
        self.title("OPlague — Driver Workbench")
        self.geometry("1120x720")
        self.minsize(820, 540)
        self._theme_name = apply_theme(self, "oplague")
        header = ttk.Frame(self, padding=(16, 12)); header.pack(fill="x")
        ttk.Label(header, text="OPLAGUE", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="Hardware inventory  /  Driver package inspection", style="Muted.TLabel").pack(side="left", padx=16)
        self.theme_button = ttk.Button(header, text="Dark theme", command=self.toggle_ui_theme)
        self.theme_button.pack(side="right")
        self.tabs = ttk.Notebook(self); self.tabs.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        inventory = ttk.Frame(self.tabs, padding=12); packages = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(inventory, text="Device inventory"); self.tabs.add(packages, text="Package inspector")
        self.device_rows: list[dict[str, str]] = []
        self.inspected_drivers: list[dict[str, Any]] = []
        metrics = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(metrics, text="Metric Lab")
        compatibility = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(compatibility, text="Compatibility & dry-run")

        registry_tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(registry_tab, text="Registry & snapshots")
        ttk.Label(
            registry_tab,
            text="Versioned JSON registry, immutable snapshot fingerprints and before/after comparison.",
            foreground="#526174",
        ).pack(anchor="w", pady=(0, 8))
        registry_actions = ttk.Frame(registry_tab)
        registry_actions.pack(fill="x", pady=(0, 8))
        ttk.Button(registry_actions, text="Capture current snapshot…", command=self.capture_registry_snapshot).pack(side="left")
        ttk.Button(registry_actions, text="Validate registry…", command=self.validate_registry_file).pack(side="left", padx=(8, 0))
        ttk.Button(registry_actions, text="Compare two registries…", command=self.compare_registry_files).pack(side="left", padx=(8, 0))
        self.registry_result = ScrolledText(registry_tab, wrap="word", font=("Consolas", 9), state="disabled")
        self.registry_result.pack(fill="both", expand=True)
        ttk.Label(
            compatibility,
            text="Exact INF hardware-ID matching only. A candidate is not a compatibility or safety verdict; no driver operation is performed.",
            style="Muted.TLabel", wraplength=1000,
        ).pack(anchor="w", pady=(0, 8))
        ttk.Button(
            compatibility, text="Build dry-run plan from current inventory",
            command=self.build_compatibility_plan, style="Primary.TButton",
        ).pack(anchor="w", pady=(0, 8))
        ttk.Button(
            compatibility, text="Build security-gated plan from JSON…",
            command=self.build_policy_plan_from_file,
        ).pack(anchor="w", pady=(0, 8))
        self.compatibility_result = ScrolledText(
            compatibility, wrap="word", font=("Consolas", 10), height=20, state="disabled"
        )
        self.compatibility_result.pack(fill="both", expand=True)
        ttk.Label(
            metrics,
            text="Compare normalized hardware / benchmark profiles using n-D metrics and weighted quadratic distance.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(0, 8))
        metric_inputs = ttk.Frame(metrics)
        metric_inputs.pack(fill="x", expand=False)
        profile_defaults = (
            ("reference", "Reference profile", '{"cpu_score": 0.82, "memory_score": 0.71, "thermal_headroom": 0.68}'),
            ("candidate", "Candidate profile", '{"cpu_score": 0.88, "memory_score": 0.66, "thermal_headroom": 0.74}'),
            ("weights", "Metric weights (optional)", '{"cpu_score": 1.0, "memory_score": 1.5, "thermal_headroom": 1.0}'),
        )
        self.metric_input_panels: list[ttk.LabelFrame] = []
        for column, (key, label, default_value) in enumerate(profile_defaults):
            panel = ttk.LabelFrame(metric_inputs, text=label, padding=6)
            panel.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 6, 0))
            self.metric_input_panels.append(panel)
            editor = ScrolledText(panel, height=6, width=34, wrap="word", font=("Consolas", 9))
            editor.insert("1.0", default_value)
            editor.pack(fill="both", expand=True)
            setattr(self, f"metric_{key}", editor)
            metric_inputs.columnconfigure(column, weight=1)
        metric_inputs.bind("<Configure>", self._layout_metric_inputs, add="+")
        metric_actions = ttk.Frame(metrics)
        metric_actions.pack(fill="x", pady=8)
        ttk.Button(metric_actions, text="Compare profiles", command=self.compare_profiles, style="Primary.TButton").pack(side="left")
        ttk.Label(
            metric_actions,
            text="JSON only · values must be normalized to [0, 1] · higher means better",
            style="Muted.TLabel",
        ).pack(side="left", padx=12)
        self.metric_result = ScrolledText(metrics, wrap="word", font=("Consolas", 10), height=14, state="disabled")
        self.metric_result.pack(fill="both", expand=True)
        bar = ttk.Frame(inventory); bar.pack(fill="x", pady=(0, 10))
        ttk.Button(bar, text="Refresh hardware", command=self.refresh_devices, style="Primary.TButton").pack(side="left")
        ttk.Label(bar, text="Read-only Windows Plug and Play inventory", style="Muted.TLabel").pack(side="left", padx=12)
        columns = ("name", "status", "manufacturer", "pnp_id")
        self.devices = ttk.Treeview(inventory, columns=columns, show="headings")
        for col, label, width in (("name","Device",280),("status","Status",90),("manufacturer","Manufacturer",170),("pnp_id","Hardware ID",410)):
            self.devices.heading(col, text=label); self.devices.column(col, width=width, minwidth=90, stretch=True)
        ybar = ttk.Scrollbar(inventory, orient="vertical", command=self.devices.yview)
        self.devices.configure(yscrollcommand=ybar.set)
        self.devices.pack(fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        self.device_records: dict[str, dict[str, Any]] = {}
        self.devices.bind("<<TreeviewSelect>>", self.show_device_details)
        self.device_details = ScrolledText(inventory, wrap="word", font=("Consolas", 9), height=7, state="disabled")
        self.device_details.pack(fill="x", expand=False, pady=(8, 0))
        tools = ttk.Frame(packages); tools.pack(fill="x", pady=(0, 10))
        ttk.Button(tools, text="Inspect INF / ZIP…", command=self.choose_package, style="Primary.TButton").pack(side="left")
        ttk.Button(tools, text="Batch inspect…", command=self.choose_packages).pack(side="left", padx=(8, 0))
        ttk.Label(tools, text="Metadata and hashes only — no extraction or execution", style="Muted.TLabel").pack(side="left", padx=12)
        self.report = ScrolledText(packages, wrap="word", font=("Consolas", 10), state="disabled")
        self.report.pack(fill="both", expand=True)
        footer = ttk.Frame(self, padding=(14, 4, 14, 10)); footer.pack(fill="x")
        self.status = tk.StringVar(value="Local inspection only — no driver installation or deployment")
        ttk.Label(footer, textvariable=self.status, style="Muted.TLabel").pack(side="left")

    def toggle_ui_theme(self) -> None:
        self._theme_name = toggle_theme(self, "oplague")
        self.theme_button.configure(text="Light theme" if self._theme_name == "dark" else "Dark theme")

    def _layout_metric_inputs(self, event: tk.Event | None = None) -> None:
        width = int(getattr(event, "width", 0) or self.winfo_width())
        columns = 3 if width >= 1080 else 2 if width >= 700 else 1
        for index, panel in enumerate(self.metric_input_panels):
            panel.grid_configure(
                row=index // columns, column=index % columns,
                padx=(0 if index % columns == 0 else 6, 0), pady=4, sticky="nsew",
            )
        for column in range(3):
            self.metric_input_panels[0].master.columnconfigure(column, weight=1 if column < columns else 0)

    def refresh_devices(self) -> None:
        self.status.set("Querying local Windows Plug and Play inventory…")
        self.refresh_button.configure(state="disabled")
        threading.Thread(target=self._device_refresh_worker, daemon=True).start()

    def _device_refresh_worker(self) -> None:
        try:
            self._device_queue.put((list_pnp_devices(), None))
        except Exception as error:
            self._device_queue.put((None, str(error)))

    def _poll_device_queue(self) -> None:
        try:
            devices, error = self._device_queue.get_nowait()
        except queue.Empty:
            devices, error = None, None
        if devices is not None or error is not None:
            self.refresh_button.configure(state="normal")
            if error is not None:
                self.status.set("Device inventory query failed")
                messagebox.showerror("Device inventory", error, parent=self)
            else:
                self.device_rows = devices
                self.device_records.clear()
                self.devices.delete(*self.devices.get_children())
                for row in devices:
                    item_id = self.devices.insert("", "end", values=(
                        row["name"], row["class"], row["status"],
                        "" if row["problem_code"] is None else row["problem_code"],
                        row["manufacturer"], row["instance_id"],
                    ))
                    self.device_records[item_id] = row
                self.status.set(f"Found {len(devices)} Plug and Play devices")
        self.after(120, self._poll_device_queue)

    def show_device_details(self, _event: Any = None) -> None:
        selection = self.devices.selection()
        if not selection:
            return
        row = self.device_records.get(selection[0])
        if row is None:
            return
        fields = (
            "instance_id", "hardware_ids", "compatible_ids", "class_guid",
            "problem_code", "present", "parent_instance_id", "service",
            "driver_provider", "driver_version", "driver_date",
        )
        details = {key: row.get(key) for key in fields}
        self.device_details.configure(state="normal")
        self.device_details.delete("1.0", "end")
        self.device_details.insert("1.0", json.dumps(details, indent=2, ensure_ascii=False))
        self.device_details.configure(state="disabled")

    def compare_profiles(self) -> None:
        try:
            reference = json.loads(self.metric_reference.get("1.0", "end").strip())
            candidate = json.loads(self.metric_candidate.get("1.0", "end").strip())
            raw_weights = self.metric_weights.get("1.0", "end").strip()
            weights = json.loads(raw_weights) if raw_weights else None
            result = analyze_device_profiles(reference, candidate, weights)
        except (ValueError, TypeError, OverflowError, json.JSONDecodeError) as error:
            self.status.set("Metric profile comparison failed")
            messagebox.showerror("Metric analysis", str(error), parent=self)
            return
        self.metric_result.configure(state="normal")
        self.metric_result.delete("1.0", "end")
        self.metric_result.insert("1.0", json.dumps(result, indent=2, ensure_ascii=False))
        self.metric_result.configure(state="disabled")
        self.tabs.select(2)
        self.status.set(
            f"Compared {result['dimension_count']} normalized metrics — "
            f"distance {result['euclidean_distance']:.6f}"
        )

    def choose_package(self) -> None:
        filename = filedialog.askopenfilename(parent=self, title="Select a driver package",
          filetypes=[("Supported packages", "*.inf *.zip"), ("INF files", "*.inf"), ("ZIP files", "*.zip"), ("All files", "*.*")])
        if not filename:
            return
        try:
            data = inspect_package(filename)
        except Exception as error:
            self.status.set("Package inspection failed")
            messagebox.showerror("Package inspection failed", str(error), parent=self); return
        self._remember_driver_records(data)
        self.report.configure(state="normal"); self.report.delete("1.0", "end")
        self.report.insert("1.0", json.dumps(data, indent=2, ensure_ascii=False))
        self.report.configure(state="disabled"); self.tabs.select(1)
        self.status.set(f"Inspected {data['file_name']} — SHA-256 calculated locally")



    def _remember_driver_records(self, report: dict[str, Any]) -> None:
        existing = {item["driver_id"] for item in self.inspected_drivers}
        for item in _driver_records_from_report(report):
            if item["driver_id"] not in existing:
                self.inspected_drivers.append(item)
                existing.add(item["driver_id"])

    def build_compatibility_plan(self) -> None:
        if not self.device_rows:
            messagebox.showinfo("Compatibility planner", "Refresh the read-only device inventory first.", parent=self)
            return
        if not self.inspected_drivers:
            messagebox.showinfo("Compatibility planner", "Inspect at least one INF or ZIP package containing a Models section first.", parent=self)
            return
        try:
            plan = build_candidate_dry_run_plan(
                self.device_rows, self.inspected_drivers,
                host_architecture=platform.machine(),
            )
        except (TypeError, ValueError, OverflowError) as error:
            self.status.set("Compatibility planning failed")
            messagebox.showerror("Compatibility planner", str(error), parent=self)
            return
        self.compatibility_result.configure(state="normal")
        self.compatibility_result.delete("1.0", "end")
        self.compatibility_result.insert("1.0", json.dumps(plan, indent=2, ensure_ascii=False))
        self.compatibility_result.configure(state="disabled")
        summary = plan["summary"]
        self.tabs.select(3)
        self.status.set(
            f"Dry-run only: {summary['candidate_edges']} exact-ID candidate edge(s); system unchanged"
        )

    def _show_registry_output(self, value: dict[str, Any]) -> None:
        self.registry_result.configure(state="normal")
        self.registry_result.delete("1.0", "end")
        self.registry_result.insert("1.0", json.dumps(value, indent=2, ensure_ascii=False))
        self.registry_result.configure(state="disabled")
        self.tabs.select(4)

    def capture_registry_snapshot(self) -> None:
        if not self.device_rows:
            messagebox.showinfo("Registry", "Refresh the read-only PnP inventory before capturing a snapshot.", parent=self)
            return
        filename = filedialog.asksaveasfilename(
            parent=self, title="Save OPlague registry snapshot",
            defaultextension=".json", filetypes=[("JSON registry", "*.json")],
        )
        if not filename:
            return
        try:
            path = Path(filename)
            registry = load_registry(path) if path.exists() else new_registry()
            packages_by_digest: dict[str, dict[str, Any]] = {}
            for item in self.inspected_drivers:
                digest = item.get("package_sha256")
                if not isinstance(digest, str) or len(digest) != 64:
                    continue
                packages_by_digest.setdefault(digest, {
                    "sha256": digest,
                    "package_id": item.get("package_name", item.get("driver_id", digest[:16])),
                    "drivers": [],
                })["drivers"].append({
                    "driver_id": item.get("driver_id"),
                    "hardware_ids": item.get("hardware_ids", []),
                    "architectures": item.get("architectures", []),
                })
            snapshot = create_snapshot(
                list(self.device_rows), list(packages_by_digest.values()),
                metrics={}, label="OPlague desktop snapshot",
            )
            updated = append_snapshot(registry, snapshot)
            save_registry(path, updated)
        except Exception as error:
            self.status.set("Snapshot save failed")
            messagebox.showerror("Registry snapshot", str(error), parent=self)
            return
        self._show_registry_output({
            "status": "saved", "registry": str(path),
            "revision": updated["revision"], "snapshot": snapshot,
        })
        self.status.set(f"Saved snapshot {snapshot['snapshot_id'][:16]}…")

    def validate_registry_file(self) -> None:
        filename = filedialog.askopenfilename(
            parent=self, title="Select OPlague JSON registry",
            filetypes=[("JSON registry", "*.json"), ("All files", "*.*")],
        )
        if not filename:
            return
        try:
            registry = load_registry(filename)
        except Exception as error:
            messagebox.showerror("Registry validation", str(error), parent=self)
            return
        self._show_registry_output({
            "status": "valid", "registry": str(filename),
            "schema": registry["schema"], "schema_version": registry["schema_version"],
            "revision": registry["revision"], "devices": len(registry["devices"]),
            "packages": len(registry["packages"]), "snapshots": len(registry["snapshots"]),
        })
        self.status.set("JSON registry validated")

    def compare_registry_files(self) -> None:
        filenames = filedialog.askopenfilenames(
            parent=self, title="Select before/after registry JSON files",
            filetypes=[("JSON registry", "*.json"), ("All files", "*.*")],
        )
        if len(filenames) != 2:
            if filenames:
                messagebox.showinfo("Snapshot diff", "Select exactly two registry files.", parent=self)
            return
        try:
            before_registry, after_registry = (load_registry(name) for name in filenames)
            if not before_registry["snapshots"] or not after_registry["snapshots"]:
                raise ValueError("Both registries must contain at least one snapshot")
            diff = snapshot_diff(before_registry["snapshots"][-1], after_registry["snapshots"][-1])
        except Exception as error:
            messagebox.showerror("Snapshot diff", str(error), parent=self)
            return
        self._show_registry_output(diff)
        self.status.set("Compared the latest snapshots from both registries")

    def build_policy_plan_from_file(self) -> None:
        filename = filedialog.askopenfilename(
            parent=self, title="Open policy-gated dry-run JSON",
            filetypes=[("JSON plan input", "*.json"), ("All files", "*.*")],
        )
        if not filename:
            return
        try:
            payload = json.loads(Path(filename).read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Policy plan input must be a JSON object")
            plan = build_policy_dry_run_plan(**payload)
        except (OSError, UnicodeError, ValueError, TypeError, json.JSONDecodeError) as error:
            messagebox.showerror("Policy-gated dry-run", str(error), parent=self)
            self.status.set("Policy-gated dry-run failed")
            return
        self.compatibility_result.configure(state="normal")
        self.compatibility_result.delete("1.0", "end")
        self.compatibility_result.insert("1.0", json.dumps(plan, indent=2, ensure_ascii=False))
        self.compatibility_result.configure(state="disabled")
        self.tabs.select(3)
        self.status.set(f"Policy-gated dry-run: {plan['status']} — no system changes were made")

    def choose_packages(self) -> None:
        filenames = filedialog.askopenfilenames(
            parent=self, title="Select driver packages",
            filetypes=[("Supported packages", "*.inf *.zip"), ("INF files", "*.inf"),
                       ("ZIP files", "*.zip"), ("All files", "*.*")])
        if not filenames:
            return
        try:
            reports = inspect_batch(filenames, inspect_package)
            data = compose_inspection_reports(reports)
        except Exception as error:
            self.status.set("Batch package inspection failed")
            messagebox.showerror("Batch package inspection failed", str(error), parent=self)
            return
        for report in reports:
            self._remember_driver_records(report)
        self.report.configure(state="normal")
        self.report.delete("1.0", "end")
        self.report.insert("1.0", json.dumps(data, indent=2, ensure_ascii=False))
        self.report.configure(state="disabled")
        self.tabs.select(1)
        totals = data["totals"]
        self.status.set(
            f"Composed {totals['packages']} package reports — bundle SHA-256 {data['bundle_sha256'][:16]}…"
        )

def main() -> int:
    OPlagueApp().mainloop()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
