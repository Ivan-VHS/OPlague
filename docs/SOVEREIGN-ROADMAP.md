# OPlague — Sovereign Roadmap 2027.1

**Локальный срез единого портфельного плана; не самостоятельная дорожная карта.**  
Канонический источник: [Reaper / SOVEREIGN-ROADMAP.md](https://github.com/Ivan-VHS/Reaper/blob/main/SOVEREIGN-ROADMAP.md)  
Машинный реестр: [sovereign-roadmap.v1.json](https://github.com/Ivan-VHS/Reaper/blob/main/sovereign-roadmap.v1.json)  
Локальная привязка: [sovereign-roadmap.binding.v1.json](sovereign-roadmap.binding.v1.json)  
Репозиторий: Ivan-VHS/OPlague · SHA источника `c34b5f187a8f27f731089bf490698934e52e8b80`

## Роль и границы

**Windows device and driver evidence workbench**  
PnP inventory, bounded package inspection, integrity evidence and reviewed compatibility decisions.

- Inventory and package inspection remain read-only by default.
- Bound archive entry count, unpacked size, path traversal and decompression.
- A candidate driver is not an installable driver; signature and target evidence are required.
- Driver install/remove and firmware/device mutation require explicit authorization and recovery.

## Единый порядок фаз

S0 — инвентаризация → S1 — Reaper semantics/toolchain → S2 — безопасная автоматизация и SVG quality gate → S3 — OS/hardware evidence → S4 — research/workbenches → S5 — game engine/game → S6 — releases/independent verification.

## Задачи владельца

### OPL-001 — Verify read-only PnP device inventory and stable identifiers
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** нет  
**Приёмка:** Windows integration fixtures, permissions and missing-device negative cases

### OPL-002 — Bound INF/ZIP/UDRV package inspection and integrity verification
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** OPL-001  
**Приёмка:** entry/size/decompression/path limits, hash/signature and malformed archive tests

### OPL-003 — Produce traceable hardware/package compatibility evidence
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** PYT-004, OPL-002  
**Приёмка:** candidate evidence never becomes installable without signature and target checks

### OPL-004 — Gate driver/device mutation behind explicit approval and recovery
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** OPL-003, RPR-005  
**Приёмка:** negative authorization, rollback and audit tests

## Глобальное правило SVG

Каждый SVG во всех репозиториях должен быть не менее 209920 байт (205 × 1024). Файл остаётся валидным, визуальный результат и доступность сохраняются; увеличивать размер бессмысленным padding запрещено. Проверку и критерии ведёт RPR-014 в каноническом реестре.

## Завершение

verified требует реализации на точном commit, свежих обязательных checks и artifact/test evidence с SHA-256. Отсутствующие, пропущенные или устаревшие проверки не считаются PASS. Приоритеты, зависимости и статус меняются только в каноническом реестре Reaper.
