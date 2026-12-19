# OPlague — System Control Center

**Главное приложение-навигатор:** control-center/index.html

Объединяет Workbench, Rust/Slint desktop, CLI и инспекционные подсистемы. Инвентаризация и анализ пакетов не изменяют систему; локальные отчёты и типизированные планы жизненного цикла могут сохраняться. Изменение драйверов/устройств недоступно до квалификации отдельного host broker, авторизации, восстановления и post-change verification.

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
- **OPlague CLI** — `tools/oplague_cli.py`: Командная точка входа для инспекций. [primary]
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

Визуальная оболочка OPlague использует Imperial Blue (#0A2463), Charcoal (#605F5E), Alabaster Grey (#E2E2E2), а Strawberry Red и Cerulean оставляет для ненадписных сигналов. Стекло применяется только к оболочке и реальным оверлеям; таблицы и доказательные данные остаются непрозрачными. Контракт: [Imperial Noir & Glass](docs/uiux/OPLAGUE_IMPERIAL_NOIR_GLASS_V1.md).
