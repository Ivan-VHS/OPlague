# Contributing to OPlague

OPlague is a local, read-only Windows device and driver evidence workbench. Keep observations separate from conclusions, and keep dry-run planning separate from system changes.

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

## Pull request expectations

Describe evidence sources, resource limits, privacy handling and the exact scope of each conclusion. Do not include live machine serials, private inventory exports or proprietary driver payloads. Avoid issue-closing keywords in PR descriptions; maintainers close issues after review.

## Shared report format

To wrap an existing JSON result in the common report metadata contract, run python tools/report_envelope.py --tool oplague --version VERSION < result.json. Keep the tool-specific payload unchanged. The optional input-file flag records a SHA-256 digest without disclosing the local path. Tests live in tests/test_report_envelope.py.

## Naming review

For a naming change, follow [the Infernal naming standard](docs/INFERNAL_NAMING_STANDARD.md). Include the current name, A/B/C alternatives, selected canonical name (or a reason to retain the existing name), semantic rationale, compatibility impact and exact verification evidence in the PR. Keep naming-only changes focused and do not silently break public, persisted or cross-repository contracts.
