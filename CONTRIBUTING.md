# Contributing to OPlague

OPlague is a local, read-only Windows device and driver evidence workbench. Keep observations separate from conclusions, and keep dry-run planning separate from system changes.

## Source of truth

- Product scope and supported commands: root `README.md`.
- Python formatting/lint configuration: root `pyproject.toml` (it does not define runtime dependencies).
- Rust ABI crate: `crates/pytyliki-diagnostics-abi/Cargo.toml`.
- Data formats and capability boundaries: `schemas/`, `project-contract.json` and `docs/`.
- Architecture decisions: [docs/adr/](docs/adr/README.md); mathematical matching/metrics: [math/](math/README.md).

Use [engineering governance v1](docs/ENGINEERING_GOVERNANCE_V1.md) for the full map and test requirements. Update the source manifest/contract first and keep docs and CI aligned.

## Before opening a pull request

1. Provide a minimal INF, ZIP metadata or synthetic hardware-ID fixture. Remove serial numbers and other personal identifiers.
2. Keep package inspection bounded and metadata-only. Never extract or execute submitted driver payloads during analysis.
3. Do not add driver installation, removal, service control, registry edits, firmware changes or privileged host mutation.
4. Exact ID matches are candidates, not proof of compatibility or safety. Structural heuristics are not malware verdicts.
5. Add deterministic tests and document input limits and known false positives.

## Local verification

```sh
python -m unittest discover -s tests -v
python tools/hardware_id_lint.py "PCI\VEN_8086&DEV_15F3" --json
python tools/validate_project_contract.py
```

## Architecture decisions and mathematical traceability

Record changes to read-only guarantees, parser boundaries, platform ownership, application launchers or federation in an ADR. Use `@math-ref MATH-OPLAGUE-<DOMAIN>-<NNN>` only for non-trivial exact matching or metric logic. References must point to input semantics, normalization, edge cases, source and tests. A candidate edge is never a compatibility certification.

## Pull request expectations

Describe evidence sources, resource limits, privacy handling and the exact scope of each conclusion. Do not include live machine serials, private inventory exports or proprietary driver payloads. Avoid issue-closing keywords in PR descriptions; maintainers close issues after review.

## Shared report format

To wrap an existing JSON result in the common report metadata contract, run python tools/report_envelope.py --tool oplague --version VERSION < result.json. Keep the tool-specific payload unchanged. The optional input-file flag records a SHA-256 digest without disclosing the local path. Tests live in tests/test_report_envelope.py.

## Naming review

For a naming change, follow [the Infernal naming standard](docs/INFERNAL_NAMING_STANDARD.md). Include the current name, A/B/C alternatives, selected canonical name (or a reason to retain the existing name), semantic rationale, compatibility impact and exact verification evidence in the PR. Keep naming-only changes focused and do not silently break public, persisted or cross-repository contracts.
