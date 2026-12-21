# System Control Center

Open the interactive navigator at [control-center/](control-center/). Its local validation entry point is `control-center/validate.py`.

Объединяет Steward Workbench, Rust/Slint desktop, CLI, Device Graph, Driver Vault, Change Planner и Recovery / Receipt review. Инвентаризация и разбор пакетов остаются без побочных эффектов; controlled apply включается только после квалификации отдельного Pytyliki broker.

## Запуск
Из корня репозитория: python -m http.server 8080 --directory control-center
Откройте http://localhost:8080.

## Проверка
python control-center/validate.py

## Главное приложение
**OPlague Desktop Workbench** — apps/desktop/src/main.rs
Нативная Slint-поверхность; ограниченный desktop prototype.

## Слои проекта
### Системные приложения
- **OPlague CLI** — `tools/oplague_cli.py`: Командная точка входа для inventory, evidence, registry, snapshots and dry-run plans. [primary]
- **Rust / Slint Desktop** — `apps/desktop/src/main.rs`: Native UI-поверхность. [partial]
- **Slint UI** — `ui/app.slint`: Декларация desktop-интерфейса. [partial]

### Вспомогательные приложения
- **PnP Inventory** — `tools/pnp_inventory.py`: Read-only инвентаризация устройств. [tool]
- **UDRV Inspector** — `tools/udrv_inspector.py`: Проверка driver package. [tool]
- **Evidence Case** — `tools/evidence_case.py`: Локальный доказательный журнал. [tool]

### Системы и подсистемы
- **Inventory Core** — `src/inventory/mod.rs`: Сбор и нормализация инвентаря. [partial]
- **Windows Inventory** — `src/inventory/windows.rs`: Windows PnP-инвентаризация. [partial]
- **UDRV Contract** — `src/udrv.rs`: Проверка manifest и целостности. [partial]
- **Driver Compatibility** — `tools/driver_compatibility.py`: Сопоставление hardware ID. [tool]
- **Steward Station** — `integrations/reaper/oplage_steward_station.rpr`: Reaper policy for repository engineering and controlled lifecycle transaction gates. [contract]
- **Privilege Broker** — Pytyliki-owned native service boundary; not yet enabled in this build. [planned]

### Фреймворки и контракты
- **Cargo Workspace** — `Cargo.toml`: Корневой Rust workspace. [primary]
- **Crates** — `crates`: Переиспользуемые библиотеки. [partial]
- **System Capability Contract** — `.architecture/system-capabilities.v1.json`: Машиночитаемые области ответственности. [docs]

### Графика и дизайн
- **Slint Workbench UI** — `ui/app.slint`: Native UI-слой. [partial]
- **IVHS Color System** — `design-system/ivhs-color-system-v1.css`: Общие цветовые токены. [primary]
- **Ivan-VHS Brand** — `assets/ivan-vhs-brand.svg`: Общий брендовый знак. [docs]

### Остальные программные слои
- **Tools** — `tools`: CLI-утилиты и адаптеры. [partial]
- **Integrations** — `integrations`: Межпроектные контракты. [partial]
- **Documentation** — `docs`: Пределы применения и evidence formats. [docs]
- **CI Workflows** — `.github/workflows`: Сборка и security checks. [tool]

## Definition of done
Наличие пути в каталоге не означает полной реализации. Готовность подтверждается только согласованными кодом, тестами, документацией, совместимостью и CI evidence. Host-приложения, прототипы и документационные контракты маркируются отдельно.

Визуальная оболочка использует общий Ivan-VHS язык: чёрная основа, белая типографика, жёлтые сигналы, системные шрифты, адаптивная сетка и reduced-motion support.
