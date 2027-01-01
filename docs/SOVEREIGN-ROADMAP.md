# OPlague — Sovereign Roadmap 2027.1

**Срез единого портфельного плана.** Самостоятельной дорожной картой этот файл не является.  
**Канонический источник:** [Ivan-VHS/Reaper / SOVEREIGN-ROADMAP.md](https://github.com/Ivan-VHS/Reaper/blob/main/SOVEREIGN-ROADMAP.md)  
**Машинный реестр:** [sovereign-roadmap.v1.json](https://github.com/Ivan-VHS/Reaper/blob/main/sovereign-roadmap.v1.json)  
**Локальная привязка:** sovereign-roadmap.binding.v1.json  
**Версия:** 2027.1 · **Репозиторий:** Ivan-VHS/OPlague

## Назначение и границы

**Роль:** Windows device and driver evidence workbench.  
**Фокус:** PnP inventory, bounded package inspection, integrity evidence and reviewed compatibility decisions.

- Inventory and package inspection remain read-only by default.
- Bound archive entry count, unpacked size, path traversal and decompression.
- A candidate driver is not an installable driver; signature and target evidence are required.
- Driver install/remove and firmware/device mutation require explicit authorization and recovery.

## Порядок портфеля

- **S0:** единая инвентаризация, владение, binding и консолидация документов.
- **S1:** семантика и toolchain Reaper.
- **S2:** типизированные межрепозиторные контракты и безопасная автоматизация.
- **S3:** нативная система, hardware и evidence.
- **S4:** исследовательские и производственные workbenches.
- **S5:** игровой движок и игра-клиент.
- **S6:** релизы, совместимость и независимая проверка.

Локальный список ниже показывает только задачи-владельцы этого репозитория. Зависимости и статусы синхронизируются с каноническим JSON. Нельзя переупорядочивать задачи локально или считать зависимость выполненной без receipt.

## Задачи репозитория

### OPL-001 — Verify read-only PnP device inventory and stable identifiers
**Фаза:** S3 · **Статус:** planned  
**Зависимости:** нет  
**Приёмка:** Windows integration fixtures, permissions and missing-device negative cases

### OPL-002 — Bound INF/ZIP/UDRV package inspection and integrity verification
**Фаза:** S3 · **Статус:** planned  
**Зависимости:** OPL-001  
**Приёмка:** entry/size/decompression/path limits, hash/signature and malformed archive tests

### OPL-003 — Produce traceable hardware/package compatibility evidence
**Фаза:** S3 · **Статус:** planned  
**Зависимости:** PYT-004, OPL-002  
**Приёмка:** candidate evidence never becomes installable without signature and target checks

### OPL-004 — Gate driver/device mutation behind explicit approval and recovery
**Фаза:** S3 · **Статус:** planned  
**Зависимости:** OPL-003, RPR-005  
**Приёмка:** negative authorization, rollback and audit tests

## Критерий завершения

Статус **verified** допустим только при наличии результата реализации на точном commit, свежих успешных обязательных checks и artifact/test evidence с SHA-256. Отсутствующие или устаревшие данные не являются PASS.

## Исполнение

Reaper формирует порядок и проверяет условия. Реализация производится в этом репозитории его нативными инструментами и языками. До прохождения S2 удалённое автономное изменение репозитория запрещено; локальные изменения — только на чистой topic branch с явным подтверждением, ограниченными путями и восстановлением.
