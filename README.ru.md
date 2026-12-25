# OPlague — среда исследования устройств и драйверов

<!-- README_LANGUAGE_SWITCHER -->
**Языки:** [English](README.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · [Українська](README.uk.md)
<!-- /README_LANGUAGE_SWITCHER -->
> Карта проектов: [единый каталог проектов Ivan-VHS](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проект входит в инженерный портфель с общей визуальной оболочкой; режим OPlague только для чтения, модель доказательств и технические границы остаются определяющими. [Стандарт портфельного бренда](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

**Инвентаризация оборудования, анализ драйверов и управляемые изменения устройств Windows.**

OPlague собирает сведения об устройствах, анализирует пакеты драйверов и формирует отчёты с происхождением данных. Отдельная система управления выполняет явно подтверждённые операции с PnP-устройствами и Driver Store в Windows.

OPlague — локальная рабочая среда для исследования компьютерных устройств и пакетов драйверов. Она читает сведения об оборудовании, проверяет метаданные выбранных пакетов, сопоставляет аппаратные идентификаторы и формирует отчёты с указанием источников. Это инструмент анализа, а не средство установки драйверов или автоматического принятия решений.


## Управление устройствами и драйверами

В рабочем столе есть отдельная вкладка управления. Она позволяет включать, отключать и перезапускать выбранное PnP-устройство; добавлять подписанный INF-пакет в Driver Store; устанавливать/обновлять пакет для одного найденного кандидата; удалять неиспользуемый пакет OEM, не критичный для загрузки.

Перед изменением показывается план, затем требуется отдельное подтверждение текстовой фразой. OPlague не повышает права самостоятельно: для изменений пользователь запускает приложение в уже повышенной Windows-сессии. Предыдущий пакет экспортируется перед обновлением/удалением. Автоматический откат ограничен проверенным случаем одного целевого устройства.

Сбор сведений и анализ пакетов остаются не изменяющими систему операциями. Текущий контур изменений работает только в Windows; прошивка, принудительное удаление активных драйверов, произвольный IOCTL и произвольная правка реестра не поддерживаются.

## Основные сценарии

## Что можно исследовать

- **Инвентаризация устройств.** Чтение Windows Plug-and-Play ID, состояния и производителя без изменения конфигурации оборудования.
- **Метаданные пакетов драйверов.** Проверка INF, ZIP и UDRV с ограничениями на пути, число элементов, размеры и сжатие.
- **Сведения о подписи.** Чтение статуса Authenticode, подписанта и временной метки для выбранных файлов. Это не универсальный вывод о безопасности.
- **Кандидаты по Hardware ID.** Нормализация идентификаторов и поиск точных совпадений. Совпадение — повод для проверки, а не подтверждение совместимости.
- **Локальные свидетельства.** Упорядоченные отчёты, версионируемые JSON-снимки, отпечатки содержимого и журналы дел с цепочкой хешей.
- **Повторяемые проверки.** OPL — ограниченный язык типизированных сценариев инспекции поддерживаемых форматов только для чтения.
- **Офлайн-работа на разных платформах.** Поддерживаемые файловые и отчётные сценарии работают в Windows, Linux и macOS. Live-инвентаризация Plug-and-Play доступна только в Windows.

| Компонент | Назначение | Чего не доказывает |
|---|---|---|
| Инвентаризация устройств | Метаданные Windows PnP | Исправность драйвера |
| Управление устройствами | Включение, отключение и перезапуск одного PnP-экземпляра | План, подтверждение и права администратора |
| Driver Store | Добавление/установка подписанных INF, удаление неиспользуемых OEM-пакетов | Резервная копия, аудит, без force |
| Анализ пакетов | Ограничения путей, записей, размеров, хешей и метаданных | Отсутствие вредоносного ПО или гарантию безопасности |
| Подписи | Метаданные подписи, издателя и времени | Безопасность подписанного драйвера |
| Hardware-ID matching | Точные нормализованные идентификаторы | Полную совместимость устройства |
| UDRV v1 | Версионированный манифест и целостность файлов | Установку или загрузку драйвера |
| OPL v1 | Типизированные ограниченные read-only планы | Произвольное исполнение кода хоста |
| Evidence Case v1 | Локальные JSON-записи и append-only hash chain | Цифровую подпись или неотказуемость |
| Rust desktop | Slint-интерфейс инвентаризации | Полный паритет с Python-инструментами |

**Требования:** Python 3.10 или новее. Для live-инвентаризации устройств нужна Windows; офлайн-проверка файлов и отчётов поддерживается и на других платформах.

Инспекция пакетов не изменяет систему. Управление устройствами и Driver Store выполняется через отдельный транзакционный путь: точная цель, ограниченный по времени план, ручное подтверждение, уже запущенная с правами администратора Windows-сессия, проверка подписи/хеша, контроль результата и локальный журнал. Прошивка firmware, принудительное удаление активных драйверов, запуск payload и загрузка проверяемых DLL не поддерживаются.

## Интерфейс рабочей среды OPlague

Проверьте пакет UDRV и создайте JSON-отчёт:

![Снимок интерфейса рабочей среды OPlague](assets/screenshots/oplague-workbench.png)

Проверьте и запустите пример OPL:

| Тема | Нормативный документ |
|---|---|
| Реализованные возможности и зрелость | [Матрица возможностей](docs/FEATURES.md) · [Статус разработки](docs/FEATURES.md) |
| Архитектура и границы модулей | [Архитектура](docs/ARCHITECTURE.md) |
| Формат пакетов драйверов | [UDRV v1](docs/UDRV_FORMAT_V1.md) |
| Синтаксис и семантика OPL | [Язык OPL v1](docs/OPL_LANGUAGE_V1.md) |
| Математические и доказательные контракты | [Математический индекс](math/README.md) |
| Зафиксированные инженерные решения | [ADR](docs/adr/README.md) |

Запустите офлайн-тесты:

~~~sh
python -m unittest discover -s tests -v
~~~

Поддерживаемый поднабор языка описан в [OPL v1](docs/OPL_LANGUAGE_V1.md), а локальный журнал свидетельств — в [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md).

## Модель безопасности

OPlague — инструмент инспекции, а не менеджер драйверов, обновлятор, установщик или средство ремонта.

- Не устанавливает, не удаляет, не включает, не отключает, не выгружает и не изменяет драйверы или устройства.
- Не загружает и не выполняет проверяемые бинарные файлы и не распаковывает импортированные архивы драйверов.
- Считает импортированные файлы недоверенными данными и применяет ограничения ресурсов и путей.
- Хеши помогают идентифицировать содержимое и его изменения, но не являются подписями издателя.
- Цепочка хешей в журнале помогает обнаружить изменения, но не является цифровой подписью.
- Совпадения Hardware ID и телеметрия — данные для проверки, а не автоматическое разрешение на применение.

## Визуальная система

Интерфейс OPlague входит в общую дизайн-систему **MORA** продуктов Ivan-VHS. Канонические названия тем — **MORA Light** и **MORA Dark**. Состояние устройства, сведения о подписи, предупреждения и ошибки всегда обозначаются текстом, а не только цветом.

## Документация

[Матрица возможностей](docs/FEATURES.md) · [Архитектура](docs/ARCHITECTURE.md) · [Информационная архитектура](docs/INFORMATION_ARCHITECTURE.md) · [Справочник OPL](docs/OPL_LANGUAGE_V1.md) · [Формат UDRV](docs/UDRV_FORMAT_V1.md) · [Релиз](docs/RELEASE.md) · [Индекс документации](docs/README.md)

Лицензия: [Apache-2.0](LICENSE).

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
