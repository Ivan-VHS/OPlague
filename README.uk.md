# OPlague: робоче середовище для пристроїв і драйверів

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проєкти портфеля мають спільну візуальну оболонку; призначення, технічні межі, зрілість і власна ідентичність кожного продукту залишаються визначальними.

**Read-only інвентаризація обладнання та аналіз пакетів драйверів.**

[English](README.md) · **Українська** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

## Можливості

- Збирає записи наявних пристроїв Windows Plug and Play за фіксованим запитом лише для читання.
- Аналізує метадані INF і структуру ZIP-пакетів з обмеженнями розміру, шляхів, кількості записів і розпакування.
- Перевіряє UDRV-маніфести, склад пакетів, заявлені розміри та хеші без запуску вмісту.
- Формує впорядковані звіти перевірки й відтворювані підсумкові відбитки.
- Порівнює нормалізовані профілі пристроїв і створює кандидатні зв'язки сумісності лише за точним збігом hardware ID.
- Пропонує необов'язкову нативну перевірку метрик через ABI Pytyliki.

## Модель безпеки

За замовчуванням аналіз не змінює систему. Кандидат сумісності є доказом для розгляду, а не рекомендацією драйвера чи сертифікацією. Зміни PnP і Driver Store виконуються окремими транзакціями з явним підтвердженням та аудитованим записом. Наявність пакета на диску не означає, що він довірений або встановлений.

## Швидкий запуск

Запустіть Python-робоче середовище з кореня репозиторію:

~~~powershell
py -3 oplague_app.py
~~~

Основна графічна версія орієнтована на Windows. Python-інструменти перевірки й аналізу працюють локально та застосовують обмеження до оброблюваних даних.

## Нативна робоча область

Репозиторій також містить Rust workspace для настільного застосунку й нативних компонентів керування пристроями. Потрібен Rust 1.85 або новіший:

~~~bash
cargo build --workspace
cargo test --workspace
~~~

## Документація

- [Контракт проєкту](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Граф сумісності пристроїв](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [Формат UDRV](docs/UDRV_FORMAT_V1.md)
- [Засіб безпеки](docs/RED_SPARROW_GUARD.md)

## Участь і ліцензія

## Матеріали для нових учасників

- [Початок роботи](GETTING_STARTED.uk.md)
- [Поширені запитання](FAQ.uk.md)

## Повнота інженерної організації репозиторію
Карта приймання проєкту за шкалою 0→100: [профіль інженерної повноти](docs/REPOSITORY_ENGINEERING_COMPLETENESS_V1.md). Машинний контракт шляхів і workflow: [repository-completeness.v1.json](repository-completeness.v1.json). Перевірка запускається командою `python tools/verify_repository_completeness.py`.

## Міграція внутрішніх frontend та архітектура

Поточні HTML/JavaScript/CSS, Slint і Tkinter surfaces описані в [Internal Frontend Migration v1](docs/INTERNAL_FRONTEND_MIGRATION_V1.md), `.vhs/frontend-migration.v1.json` і `examples/frontend-migration.oplag`. Reaper є цільовою мовою для view/application semantics; Pytyliki — запланований власник native host/rendering. OPLAG лише зберігає inventory і не рендерить UI. Старі frontends залишаються compatibility surfaces, доки заміна не стане виконуваною й не пройде parity tests.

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

Python Workbench запускається через `oplague_app.py`. Rust workspace містить `oplague-core`, `oplague-hardware` та `oplague-desktop`; це окрема поверхня застосунку й adapters.

## Межі керування пристроями

Керування стосується лише одного точно вказаного target. Для кожної зміни обов'язкові конкретний PnP instance, чинний план, typed confirmation, уже elevated Windows session, перевірки пакета/підпису, перевірка стану після операції та локальний audit record.

Read-only inventory і package inspection доступні як evidence workflows. Окремий management path працює лише у Windows; не підтримуються flashing firmware, примусове видалення активних драйверів, raw device IOCTL та довільне редагування registry. OPlague не виконує package payload, не завантажує DLL, що перевіряються, і не сертифікує сумісність пристроїв. Hash ідентифікує bytes, але не замінює підпис видавця.

## Вимоги та встановлення

- Python 3.10+ для Python Workbench та інструментів.
- Rust 1.85+ і Cargo для Rust workspace.
- Windows для live Plug-and-Play collection.

Встановлення user-space пакетів OPlague:

```sh
python .ivhs-package-manager/installer.py
python .ivhs-package-manager/installer.py list
python .ivhs-package-manager/installer.py install <package-id> --target ~/Applications/OPlague
python .ivhs-package-manager/installer.py verify --target ~/Applications/OPlague
```

Кожен пакет розміщується в окремій підтеці. Використовуй точний ID із виводу `list`. Інсталятор додає лише OPlague user-space application packages і **не встановлює, не оновлює, не вмикає та не завантажує драйвери пристроїв**. Див. [інструкцію інсталятора](.ivhs-package-manager/README.md) і [каталог пакетів](.ivhs-package-manager/catalog.json).

## Збирання, тести та CLI

Python inspection Workbench і Rust/Slint desktop workspace мають окремі runtime boundaries, але перевіряються однією командою репозиторію:

```sh
make check
```

Вона запускає Python CLI/Workbench tests і verification commands, Rust formatting, workspace tests, Clippy та Slint desktop build. Windows portable Python package проходить окремий Windows packaging/smoke-test workflow.

Запуск Python Workbench:

```sh
python oplague_app.py
```

Створення плану встановлення/оновлення драйвера для review:

```sh
python -m tools.oplague_cli dry-run plan driver-plan-input.json > driver-plan.json
```

Застосування перевіреного плану або керування одним точним PnP device в elevated Windows terminal:

```powershell
python -m tools.oplague_cli driver apply driver-plan.json --backup-dir D:\OPlagueBackups --confirm "APPLY OPLAGUE DRIVER CHANGE"
python -m tools.oplague_cli driver device restart "PCI\VEN_1234&DEV_5678\INSTANCE" --confirm "APPLY OPLAGUE DRIVER CHANGE"
```

Додаткові перевірки:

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

OPLAG v2 cloud plan — provider-neutral typed plan і manifest, а не команда на автоматичне provision cloud resources. Rust workspace використовує edition 2024 і типово забороняє unsafe Rust; Slint-generated bindings мають вузький виняток для code generation. Збирання native desktop target не робить Windows-only device collection переносимим.

## Evidence, документація та федеративна перевірка

Evidence Case v1 зберігає локальні JSON records і append-only hash chain; це не цифровий підпис і не гарантія non-repudiation. Див. [Evidence Case guide](docs/OPLAGUE_EVIDENCE_CASE_V1.md).

- [Architecture](docs/ARCHITECTURE.md)
- [Feature matrix](docs/FEATURES.md)
- [UDRV v1 format](docs/UDRV_FORMAT_V1.md)
- [OPL language](docs/OPL_LANGUAGE_V1.md)
- [OPLAG Cloud Language v2](docs/OPLAG_CLOUD_LANGUAGE_V2.md)
- [Steward transaction architecture](docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md)
- [ChatGPT × GitHub Steward Station](docs/CHATGPT_GITHUB_STATION_V1.md)
- [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)

OPlague публікує read-only Python, Rust та OPL verification stages у `.vhs/toolchain.json`. Із локального Reaper checkout:

```sh
python tools/federated_toolchain.py --project oplague
```

Shared runner не встановлює, не видаляє, не вмикає, не вимикає та не завантажує драйвери. Ліцензія OPlague — [Apache-2.0](LICENSE). Перед зміною parser, schemas, matching або evidence semantics прочитай [CONTRIBUTING.md](CONTRIBUTING.md).
