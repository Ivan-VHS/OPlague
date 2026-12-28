# Functional Compression Contract — OPlague

**Target:** OPlague read-only hardware and package inspection  
**Status:** Target architecture added; implementation refactor remains gated on caller/dependency audit and parity tests.

Объединить десятки операций анализа в четыре механизма, сохранив read-only security boundary и отдельные Rust/native/platform handlers.

## Four public orchestration mechanisms

| Mechanism | Responsibility | Existing operation families absorbed |
|---|---|---|
| `resolve` | Принять package metadata, INF/ZIP entries, hashes, signature evidence и device inventory; нормализовать их в проверенные records. | archive/INF parsing, hashing, signature normalization, PnP inventory normalization, catalog lookup |
| `plan` | Построить deterministic device graph, package match и dry-run driver plan; неизвестные или устаревшие сведения закрывают решение. | device graph construction, architecture classification, driver matching, preflight and dry-run planning |
| `execute` | Выполнить только read-only inspection, verification и analysis handlers; запретить загрузку, установку, удаление и запуск driver payload. | metadata inspection, archive validation, trust assessment, relationship analysis, report calculations |
| `commit` | Сформировать append-only receipt, report, evidence lineage и telemetry; не менять состояние устройств или драйверов. | report serialization, local history append, evidence receipt, telemetry emission |

## Implementation owners

- `crates/oplague-core/`
- `crates/oplague-hardware/`
- `native/device_inventory/`
- `integrations/reaper/`
- `crates/oplague-manager/`
- `native/`
- `apps/desktop/`
- `docs/`
- `tests/`

## Non-negotiable guards

- Никакой install/load/enable/remove/execute для драйверов или package payloads.
- Plan/preview никогда не является разрешением на mutation.
- OPL .opl и OPLAG .oplag остаются разными типами.
- Unknown/stale evidence fails closed; source attribution сохраняется в каждом receipt.

## Migration order

1. Inventory exported functions and real call sites; separate wrappers, data/config and leaf algorithms.
2. Move repeated formats, presets, thresholds, units and profiles into typed registries.
3. Route public operations through the four mechanisms while keeping specialized handlers behind them.
4. Add old/new parity tests for normal, boundary, failure, determinism and compatibility cases.
5. Delete a duplicate public implementation only after proving it has no remaining callers and CI passes.

**Important:** This contract does not claim that the source-code migration is already complete. It defines the safe target and the exact migration gate; existing implementation files are intentionally untouched in this first commit.
