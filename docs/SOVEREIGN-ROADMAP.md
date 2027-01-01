# OPlague — Sovereign Roadmap 2027.1

**Локальный срез единого портфельного плана.** Не является самостоятельной дорожной картой.  
**Канонический источник:** [Ivan-VHS/Reaper/SOVEREIGN-ROADMAP.md](https://github.com/Ivan-VHS/Reaper/blob/main/SOVEREIGN-ROADMAP.md)  
**Машинный реестр:** [sovereign-roadmap.v1.json](https://github.com/Ivan-VHS/Reaper/blob/main/sovereign-roadmap.v1.json)  
**Локальная привязка:** [sovereign-roadmap.binding.v1.json](sovereign-roadmap.binding.v1.json)  
**Версия:** 2027.1 · **Репозиторий:** Ivan-VHS/OPlague  
**Сгенерировано из SHA:** `cb5c60fa3ab946dc2e64e5469577fb77295b810a`

## Роль и границы

**Роль:** Windows device and driver evidence workbench.  
**Фокус:** PnP inventory, bounded package inspection, integrity evidence and reviewed compatibility decisions.

- Inventory and package inspection remain read-only by default.
- Bound archive entry count, unpacked size, path traversal and decompression.
- A candidate driver is not an installable driver; signature and target evidence are required.
- Driver install/remove and firmware/device mutation require explicit authorization and recovery.

## Единый порядок фаз

S0 — инвентаризация и консолидация → S1 — семантика и toolchain Reaper → S2 — межрепозиторные контракты и безопасная автоматизация → S3 — нативная система и hardware evidence → S4 — исследования и workbenches → S5 — движок и игра-клиент → S6 — релизы и независимая проверка.

Портфельный приоритет, зависимости и статус определяются только каноническим реестром Reaper. Локальный список ниже — фильтр задач с владельцем `oplague`.

## Задачи этого репозитория

### OPL-001 — Verify read-only PnP device inventory and stable identifiers
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** нет  
**Критерий приёмки:** Windows integration fixtures, permissions and missing-device negative cases

### OPL-002 — Bound INF/ZIP/UDRV package inspection and integrity verification
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** OPL-001  
**Критерий приёмки:** entry/size/decompression/path limits, hash/signature and malformed archive tests

### OPL-003 — Produce traceable hardware/package compatibility evidence
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** PYT-004, OPL-002  
**Критерий приёмки:** candidate evidence never becomes installable without signature and target checks

### OPL-004 — Gate driver/device mutation behind explicit approval and recovery
**Фаза:** S3 · **Статус:** planned · **Риск:** medium  
**Зависимости:** OPL-003, RPR-005  
**Критерий приёмки:** negative authorization, rollback and audit tests

## Условия завершения

Задача получает статус **verified** только при наличии реализации на точном commit, свежих успешных обязательных checks и artifact/test evidence с SHA-256. Неизвестные, пропущенные или устаревшие проверки не считаются PASS. Технические спецификации и evidence-файлы остаются подчинёнными источниками; их наличие само по себе не означает выполнения задачи.

Изменение портфельного объёма, фаз, зависимостей и приоритетов производится в Reaper. До прохождения S2 удалённый автономный apply закрыт; локальные правки — только на чистой topic branch, с разрешёнными путями, явным одобрением и обратимым изменением.
