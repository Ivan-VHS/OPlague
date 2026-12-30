"""Select software-GPU compatibility targets from a bounded per-vendor catalog."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

DEFAULT_CATALOG = Path(__file__).resolve().parents[1] / "catalogs" / "software_gpu_targets.v1.json"
SCHEMA = "oplage.softgpu-target-catalog.v1"

class CatalogError(ValueError):
    """Catalog or target selection violates the compatibility policy."""

def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)

def validate_catalog(payload: Any) -> dict[str, Any]:
    required = {"schema", "catalog_observed_on", "max_generation_lag", "generation_scope", "profiles"}
    if not isinstance(payload, dict) or set(payload) != required:
        raise CatalogError("catalog root fields do not match v1 contract")
    if payload["schema"] != SCHEMA or payload["generation_scope"] != "vendor_family":
        raise CatalogError("unsupported catalog schema or generation scope")
    if payload["max_generation_lag"] != 2:
        raise CatalogError("policy requires a two-generation compatibility window")
    if not isinstance(payload["catalog_observed_on"], str):
        raise CatalogError("catalog_observed_on must be text")
    profiles = payload["profiles"]
    if not isinstance(profiles, list) or not profiles:
        raise CatalogError("catalog must contain profiles")
    seen: set[str] = set()
    heads: dict[str, int] = {}
    fields = {"id", "vendor", "family", "architecture", "generation", "catalog_head_generation", "source_url"}
    for index, profile in enumerate(profiles):
        if not isinstance(profile, dict) or set(profile) != fields | {"models"}:
            raise CatalogError(f"profile {index} has unexpected fields")
        for name in ("id", "vendor", "family", "architecture", "source_url"):
            if not isinstance(profile[name], str) or not profile[name].strip():
                raise CatalogError(f"profile {index} has empty {name}")
        if not isinstance(profile["models"], list) or not profile["models"] or any(not isinstance(model, str) or not model.strip() for model in profile["models"]):
            raise CatalogError(f"invalid model list in {profile['id']}")
        if len(set(profile["models"])) != len(profile["models"]):
            raise CatalogError(f"duplicate model in {profile['id']}")
        if profile["id"] in seen:
            raise CatalogError(f"duplicate profile id: {profile['id']}")
        seen.add(profile["id"])
        if profile["vendor"] not in {"nvidia", "amd"}:
            raise CatalogError(f"unsupported vendor in {profile['id']}")
        if not _is_int(profile["generation"]) or profile["generation"] < 1:
            raise CatalogError(f"invalid generation in {profile['id']}")
        head = profile["catalog_head_generation"]
        if not _is_int(head) or head < profile["generation"]:
            raise CatalogError(f"invalid catalog head in {profile['id']}")
        previous = heads.setdefault(profile["vendor"], head)
        if previous != head:
            raise CatalogError(f"inconsistent head for {profile['vendor']}")
    return payload

def load_catalog(path: Path = DEFAULT_CATALOG) -> dict[str, Any]:
    try:
        return validate_catalog(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogError(f"cannot read catalog {path}: {exc}") from exc

def selectable_profiles(vendor: str, catalog: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    checked = validate_catalog(catalog) if catalog is not None else load_catalog()
    key = vendor.strip().lower()
    entries = [item for item in checked["profiles"] if item["vendor"] == key]
    if not entries:
        raise CatalogError(f"no catalog entries for vendor: {key}")
    head = entries[0]["catalog_head_generation"]
    oldest = head - checked["max_generation_lag"]
    return sorted((item for item in entries if oldest <= item["generation"] <= head),
                  key=lambda item: item["generation"], reverse=True)

def select_profile(vendor: str, profile_id: str, catalog: dict[str, Any] | None = None) -> dict[str, Any]:
    for item in selectable_profiles(vendor, catalog):
        if item["id"] == profile_id:
            return item
    raise CatalogError(f"profile {profile_id!r} is outside the current plus two predecessor generations")

def select_model(
    vendor: str,
    profile_id: str,
    model_name: str,
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Select one exact SKU from an eligible architecture profile."""
    profile = select_profile(vendor, profile_id, catalog)
    if model_name not in profile["models"]:
        raise CatalogError(
            f"model {model_name!r} is not listed under eligible profile {profile_id!r}"
        )
    return {
        **profile,
        "selected_model": model_name,
        "selection_kind": "compatibility_target_only",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List architecture targets up to two generations behind the catalog head.")
    parser.add_argument("--vendor", required=True, choices=("nvidia", "amd"))
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--profile-id")
    parser.add_argument("--model", help="select an exact SKU within --profile-id")
    args = parser.parse_args(argv)
    try:
        catalog = load_catalog(args.catalog)
        if args.model and not args.profile_id:
            parser.error("--model requires --profile-id")
        if args.model:
            result = select_model(args.vendor, args.profile_id, args.model, catalog)
        else:
            result = (
                select_profile(args.vendor, args.profile_id, catalog)
                if args.profile_id
                else selectable_profiles(args.vendor, catalog)
            )
    except CatalogError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
