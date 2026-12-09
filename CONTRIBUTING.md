# Contributing to OPlague

OPlague is a local Windows device/driver evidence workbench with a separate, reversible gaming power-plan workflow. Contributions must preserve bounded inspection, clear evidence provenance and safe system boundaries.

## Source of truth

- Product scope and supported commands: root `README.md`.
- Python formatting/lint configuration: root `pyproject.toml` (it does not define runtime dependencies).
- Rust ABI crate: `crates/pytyliki-diagnostics-abi/Cargo.toml`.
- Data formats and capability boundaries: `schemas/`, `project-contract.json` and `docs/`.
- Architecture decisions: [docs/adr/](docs/adr/README.md); mathematical matching/metrics: [math/](math/README.md).

Use [engineering governance v1](docs/ENGINEERING_GOVERNANCE_V1.md) for the full map and test requirements. Update the source manifest/contract first and keep docs and CI aligned.

## Source of truth

- Product scope and supported commands: README.md.
- Python lint configuration: pyproject.toml (tooling only, not runtime dependencies).
- Rust ABI crate: crates/pytyliki-diagnostics-abi/Cargo.toml.
- Data contracts: schemas/ and project-contract.json.
- Architecture decisions: docs/adr/; matching/metrics: math/README.md.

See [engineering governance](docs/ENGINEERING_GOVERNANCE_V1.md); update the owning manifest/contract first, then keep docs and CI aligned.

## Architecture decisions and mathematical traceability

Record changes to read-only guarantees, parser boundaries, platform ownership, launchers or federation in ADRs. Use `@math-ref MATH-OPLAGUE-<DOMAIN>-<NNN>` only for non-trivial matching/metric logic, with normalization semantics, resource limits, source and tests. Candidate edges never certify compatibility.

## Before opening a pull request

1. Use synthetic or sanitized fixtures; remove serial numbers, private paths and personal identifiers.
2. Keep INF/ZIP/UDRV inspection metadata-only and bounded. Do not extract or execute driver payloads.
3. Do not add driver installation, removal, service control, registry mutation, firmware changes or privileged host writes.
4. Treat exact hardware-ID matches as candidates, not compatibility or safety verdicts.
5. Keep gaming-session system changes explicit, snapshot-backed and guarded on restore.
6. Update the English, Ukrainian, Russian and Simplified Chinese documentation when public behavior changes.

## Local verification

~~~sh
python -m compileall -q oplague_app.py oplage_app.py tests
python tools/validate_visual_canon.py ui_theme.py
python -m unittest discover -s tests -v
python -m oplague --verify
git diff --check
~~~

For UDRV changes, also run the relevant inspector tests and validate against the versioned schema.

## Architecture decisions and mathematical traceability

Record changes to read-only guarantees, parser boundaries, platform ownership, application launchers or federation in an ADR. Use `@math-ref MATH-OPLAGUE-<DOMAIN>-<NNN>` only for non-trivial exact matching or metric logic. References must point to input semantics, normalization, edge cases, source and tests. A candidate edge is never a compatibility certification.

## Pull request expectations

Describe the input format, bounds, evidence source, safety implications, platform limitations and test cases. Label desktop screenshots and authored architecture illustrations accurately. Keep docs aligned with [FEATURES.md](docs/FEATURES.md) and [DOCUMENTATION_CONTROL.md](docs/DOCUMENTATION_CONTROL.md).

## Security

To wrap an existing JSON result in the common report metadata contract, run python tools/report_envelope.py --tool oplague --version VERSION < result.json. Keep the tool-specific payload unchanged. The optional input-file flag records a SHA-256 digest without disclosing the local path. Tests live in tests/test_report_envelope.py.

## Independent approval

All non-trivial changes follow the [PNO independent approval protocol](docs/INDEPENDENT_APPROVAL_PROTOCOL.md). Automated CI success is not independent approval. Reviews count only when they attest the exact current head SHA, declare conflicts and identify concrete evidence. OPlague changes affecting driver manifests, device inspection, native FFI, security boundaries or integration contracts use the high-assurance path. A simulated result is not evidence of physical-device behavior.

## Approval, budget and language policy

Follow [APPROVAL_BUDGET_LANGUAGE_POLICY_V1](docs/APPROVAL_BUDGET_LANGUAGE_POLICY_V1.md). C/C++/C# selection is module- and target-driven; preserve read-only/device or audio/threading boundaries as applicable. Non-zero spending remains disallowed until financial thresholds are explicitly configured. A green CI run is not independent approval.
