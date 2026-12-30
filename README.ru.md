# OPlague: рабочая среда для устройств и драйверов

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проекты портфеля используют общую визуальную оболочку; назначение, технические границы, зрелость и собственная идентичность каждого продукта остаются определяющими.

**Инструмент read-only инвентаризации оборудования и анализа пакетов драйверов.**

[English](README.md) · [Українська](README.uk.md) · **Русский** · [简体中文](README.zh-CN.md)

## Возможности

- Получает записи существующих устройств Windows Plug and Play фиксированным запросом только для чтения.
- Анализирует метаданные INF и структуру ZIP-пакетов с ограничениями размера, путей, числа записей и распаковки.
- Проверяет UDRV-манифесты, состав пакетов, заявленные размеры и хеши, не запуская их содержимое.
- Формирует упорядоченные отчёты проверки и воспроизводимые итоговые отпечатки.
- Сравнивает нормализованные профили устройств и создаёт кандидаты совместимости только при точном совпадении hardware ID.
- Предлагает необязательную нативную проверку метрик через ABI Pytyliki.

## Модель безопасности

По умолчанию анализ не изменяет систему. Кандидат совместимости — это свидетельство для рассмотрения, а не рекомендация драйвера или сертификация. Изменения PnP и Driver Store выполняются отдельными транзакциями с явным подтверждением и записью аудита. Наличие пакета на диске не означает, что он доверен или установлен.

## Быстрый запуск

Запустите Python-рабочую среду из корня репозитория:

~~~powershell
py -3 oplague_app.py
~~~

Основная графическая версия ориентирована на Windows. Python-инструменты проверки и анализа работают локально и применяют ограничения к обрабатываемым данным.

## Нативная рабочая область

Репозиторий также содержит Rust workspace для настольного приложения и нативных компонентов управления устройствами. Требуется Rust 1.85 или новее:

~~~bash
cargo build --workspace
cargo test --workspace
~~~

## Документация

- [Контракт проекта](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Граф совместимости устройств](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [Формат UDRV](docs/UDRV_FORMAT_V1.md)
- [Модуль безопасности](docs/RED_SPARROW_GUARD.md)

## Участие и лицензия

## Материалы для новых участников

- [Начало работы](GETTING_STARTED.ru.md)
- [Частые вопросы](FAQ.ru.md)

## Полнота инженерной организации репозитория
Карта приёмки проекта по шкале 0→100: [профиль инженерной полноты](docs/REPOSITORY_ENGINEERING_COMPLETENESS_V1.md). Машинный контракт путей и workflow: [repository-completeness.v1.json](repository-completeness.v1.json). Проверка запускается командой `python tools/verify_repository_completeness.py`.

## Миграция внутренних frontend и архитектура

Текущие HTML/JavaScript/CSS, Slint и Tkinter surfaces описаны в [Internal Frontend Migration v1](docs/INTERNAL_FRONTEND_MIGRATION_V1.md), `.vhs/frontend-migration.v1.json` и `examples/frontend-migration.oplag`. Reaper является целевым языком для view/application semantics; Pytyliki — предполагаемый владелец native host/rendering. OPLAG только хранит inventory и не рендерит UI. Старые frontends остаются compatibility surfaces, пока замена не станет исполняемой и не пройдёт parity tests.

```text
device / driver package / saved report
              |
              v
    bounded inspection adapters
              |
       +------+------+
       v             v
   device facts   package facts
       +------+------+
              v
       evidence + change plan
              |
              v
        local JSON report
              |
              v
      approved transaction plan
              |
        PnPUtil + audit + verify
```

Python Workbench запускается через `oplague_app.py`. Rust workspace содержит `oplague-core`, `oplague-hardware` и `oplague-desktop`; это отдельная поверхность приложения и adapters.

## Границы управления устройствами

Управление касается только одного точно указанного target. Для каждого изменения обязательны конкретный PnP instance, неистёкший план, typed confirmation, уже elevated Windows session, проверки пакета/подписи, проверка состояния после операции и локальная audit record.

Read-only inventory и package inspection доступны как evidence workflows. Отдельный management path работает только в Windows; не поддерживаются flashing firmware, принудительное удаление активных драйверов, raw device IOCTL и произвольное редактирование registry. OPlague не исполняет package payload, не загружает инспектируемые DLL и не сертифицирует совместимость устройств. Hash идентифицирует bytes, но не заменяет подпись издателя.

## Требования и установка

- Python 3.10+ для Python Workbench и инструментов.
- Rust 1.85+ и Cargo для Rust workspace.
- Windows для live Plug-and-Play collection.

Установка user-space пакетов OPlague:

```sh
python .ivhs-package-manager/installer.py
python .ivhs-package-manager/installer.py list
python .ivhs-package-manager/installer.py install <package-id> --target ~/Applications/OPlague
python .ivhs-package-manager/installer.py verify --target ~/Applications/OPlague
```

Каждый пакет размещается в отдельной подпапке. Используй точный ID из вывода `list`. Установщик добавляет только OPlague user-space application packages и **не устанавливает, не обновляет, не включает и не загружает драйверы устройств**. См. [руководство установщика](.ivhs-package-manager/README.md) и [каталог пакетов](.ivhs-package-manager/catalog.json).

## Сборка, тесты и CLI

Python inspection Workbench и Rust/Slint desktop workspace имеют отдельные runtime boundaries, но проверяются одной командой репозитория:

```sh
make check
```

Она запускает Python CLI/Workbench tests и verification commands, Rust formatting, workspace tests, Clippy и Slint desktop build. Windows portable Python package проходит отдельный Windows packaging/smoke-test workflow.

Запуск Python Workbench:

```sh
python oplague_app.py
```

Создание плана установки/обновления драйвера для review:

```sh
python -m tools.oplague_cli dry-run plan driver-plan-input.json > driver-plan.json
```

Применение проверенного плана или управление одним точным PnP device в elevated Windows terminal:

```powershell
python -m tools.oplague_cli driver apply driver-plan.json --backup-dir D:\OPlagueBackups --confirm "APPLY OPLAGUE DRIVER CHANGE"
python -m tools.oplague_cli driver device restart "PCI\VEN_1234&DEV_5678\INSTANCE" --confirm "APPLY OPLAGUE DRIVER CHANGE"
```

Дополнительные проверки:

```sh
python tools/udrv_inspector.py path/to/package.udrv --json
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
python -m oplag check examples/cloud-platform.oplag
python -m oplag build examples/cloud-platform.oplag --output build/cloud-platform.manifest.json
python -m unittest discover -s tests -v
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
```

OPLAG v2 cloud plan — provider-neutral typed plan и manifest, а не команда на автоматическое provision cloud resources. Rust workspace использует edition 2024 и по умолчанию запрещает unsafe Rust; Slint-generated bindings имеют узкое исключение для code generation. Сборка native desktop target не делает Windows-only device collection переносимым.

## Evidence, документация и федеративная проверка

Evidence Case v1 хранит локальные JSON records и append-only hash chain; это не цифровая подпись и не гарантия non-repudiation. См. [Evidence Case guide](docs/OPLAGUE_EVIDENCE_CASE_V1.md).

- [Architecture](docs/ARCHITECTURE.md)
- [Feature matrix](docs/FEATURES.md)
- [UDRV v1 format](docs/UDRV_FORMAT_V1.md)
- [OPL language](docs/OPL_LANGUAGE_V1.md)
- [OPLAG Cloud Language v2](docs/OPLAG_CLOUD_LANGUAGE_V2.md)
- [Steward transaction architecture](docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md)
- [ChatGPT × GitHub Steward Station](docs/CHATGPT_GITHUB_STATION_V1.md)
- [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)

OPlague публикует read-only Python, Rust и OPL verification stages в `.vhs/toolchain.json`. Из локального Reaper checkout:

```sh
python tools/federated_toolchain.py --project oplague
```

Shared runner не устанавливает, не удаляет, не включает, не отключает и не загружает драйверы. Лицензия OPlague — [Apache-2.0](LICENSE). Перед изменением parser, schemas, matching или evidence semantics прочитай [CONTRIBUTING.md](CONTRIBUTING.md).
