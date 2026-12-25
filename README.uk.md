# OPlague — середовище інспекції пристроїв і драйверів

<!-- README_LANGUAGE_SWITCHER -->
**Мови:** [English](README.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · [Українська](README.uk.md)
<!-- /README_LANGUAGE_SWITCHER -->
> Мапа проєктів: [єдиний каталог проєктів Ivan-VHS](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проєкт є частиною інженерного портфеля зі спільною візуальною оболонкою; режим OPlague лише для читання, модель доказів і технічні межі залишаються визначальними. [Стандарт бренду портфеля](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

**Інвентаризація обладнання, аналіз драйверів і керовані зміни пристроїв Windows.**

OPlague збирає відомості про пристрої, аналізує пакети драйверів і формує звіти з походженням даних. Окрема система керування виконує явно підтверджені операції з PnP-пристроями та Driver Store у Windows.

OPlague — локальне робоче середовище для дослідження комп’ютерних пристроїв і пакетів драйверів. Воно читає відомості про обладнання, перевіряє метадані вибраних пакетів, зіставляє апаратні ідентифікатори та формує звіти з походженням даних. Це інструмент аналізу, а не засіб встановлення драйверів чи автоматичного ухвалення рішень.


## Керування пристроями та драйверами

У робочому столі є окрема вкладка керування. Вона дозволяє вмикати, вимикати й перезапускати вибраний PnP-пристрій; додавати підписаний INF-пакет у Driver Store; встановлювати/оновлювати пакет для одного знайденого кандидата; видаляти невикористаний OEM-пакет, не критичний для завантаження.

Перед зміною показується план, після чого потрібне окреме підтвердження текстовою фразою. OPlague не підвищує права самостійно: для змін користувач запускає застосунок у вже підвищеній Windows-сесії. Попередній пакет експортується перед оновленням/видаленням. Автоматичне відновлення обмежене перевіреним випадком одного цільового пристрою.

Збір відомостей та аналіз пакетів залишаються операціями без змін системи. Поточний контур змін працює лише у Windows; прошивка, примусове видалення активних драйверів, довільний IOCTL і довільне редагування реєстру не підтримуються.

## Основні сценарії

## Що можна дослідити

- **Інвентаризація пристроїв.** Читання Windows Plug-and-Play ID, стану й виробника без зміни конфігурації обладнання.
- **Метадані пакетів драйверів.** Перевірка INF, ZIP і UDRV з обмеженнями шляхів, кількості елементів, розмірів і стиснення.
- **Відомості про підпис.** Читання статусу Authenticode, підписувача й часової позначки для вибраних файлів. Це не універсальний висновок про безпеку.
- **Кандидати за Hardware ID.** Нормалізація ідентифікаторів і виявлення точних збігів. Збіг є підказкою для перевірки, а не підтвердженням сумісності.
- **Локальні свідчення.** Упорядковані звіти, версіоновані JSON-знімки, відбитки вмісту та журнали справ із ланцюжком хешів.
- **Повторювані перевірки.** OPL — обмежена мова типізованих сценаріїв інспекції підтримуваних форматів лише для читання.
- **Офлайн-робота на різних платформах.** Підтримувані файлові та звітні сценарії працюють у Windows, Linux і macOS. Live-інвентаризація Plug-and-Play доступна лише у Windows.

| Компонент | Призначення | Чого не доводить |
|---|---|---|
| Інвентаризація пристроїв | Метадані Windows PnP | Справність драйвера |
| Керування пристроями | Увімкнення, вимкнення й перезапуск одного PnP-екземпляра | План, підтвердження та права адміністратора |
| Driver Store | Додавання/встановлення підписаних INF, видалення невикористаних OEM-пакетів | Резервна копія, аудит, без force |
| Аналіз пакетів | Обмеження шляхів, записів, розмірів, хешів і метаданих | Відсутність malware або гарантію безпеки |
| Підписи | Метадані підпису, видавця й часу | Безпечність підписаного драйвера |
| Hardware-ID matching | Точні нормалізовані ідентифікатори | Повну сумісність пристрою |
| UDRV v1 | Версіонований маніфест і цілісність файлів | Встановлення або завантаження драйвера |
| OPL v1 | Типізовані обмежені read-only плани | Довільне виконання коду хоста |
| Evidence Case v1 | Локальні JSON-записи й append-only hash chain | Цифровий підпис або невідмовність |
| Rust desktop | Slint-інтерфейс інвентаризації | Повний паритет із Python-інструментами |

**Вимоги:** Python 3.10 або новіший. Для live-інвентаризації пристроїв потрібна Windows; офлайн-перевірка файлів і звітів підтримується на інших платформах.

Інспекція пакетів не змінює систему. Керування пристроями та Driver Store проходить окремий транзакційний шлях: точна ціль, обмежений у часі план, ручне підтвердження, вже підвищена Windows-сесія, перевірка підпису/хешу, контроль результату й локальний журнал. Прошивка firmware, примусове видалення активних драйверів, запуск payload і завантаження перевірюваних DLL не підтримуються.

![Візуальний preview робочого середовища OPlague](assets/screenshots/oplague-workbench.png)

Перевірте пакет UDRV і створіть JSON-звіт:

| Тема | Нормативний документ |
|---|---|
| Реалізовані можливості та зрілість | [Матриця можливостей](docs/FEATURES.md) · [Статус розробки](docs/FEATURES.md) |
| Архітектура та межі модулів | [Архітектура](docs/ARCHITECTURE.md) |
| Формат пакетів драйверів | [UDRV v1](docs/UDRV_FORMAT_V1.md) |
| Синтаксис і семантика OPL | [Мова OPL v1](docs/OPL_LANGUAGE_V1.md) |
| Математичні та доказові контракти | [Математичний покажчик](math/README.md) |
| Зафіксовані інженерні рішення | [ADR](docs/adr/README.md) |

Перевірте та запустіть приклад OPL:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

Запустіть офлайн-тести:

~~~sh
python -m unittest discover -s tests -v
~~~

Для підтримуваного піднабору мови дивіться [OPL v1](docs/OPL_LANGUAGE_V1.md), а для журналу локальних свідчень — [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md).

## Модель безпеки

OPlague — інструмент інспекції, а не менеджер драйверів, оновлювач, інсталятор чи засіб ремонту.

- Не встановлює, не видаляє, не вмикає, не вимикає, не вивантажує й не змінює драйвери або пристрої.
- Не завантажує та не виконує перевірювані бінарні файли й не розпаковує імпортовані архіви драйверів.
- Вважає імпортовані файли недовіреними даними та застосовує обмеження ресурсів і шляхів.
- Хеші допомагають ідентифікувати вміст та його зміни, але не є підписами видавця.
- Ланцюжок хешів у журналі виявляє зміни, але не є цифровим підписом.
- Збіги Hardware ID та телеметрія — це дані для перевірки, а не автоматичний дозвіл на застосування.

## Візуальна система

Інтерфейс OPlague належить до спільної дизайн-системи **MORA** для продуктів Ivan-VHS. Канонічні назви тем — **MORA Light** і **MORA Dark**. Стан пристрою, відомості про підпис, попередження та помилки завжди позначаються текстом, а не лише кольором.

## Документація

[Матриця можливостей](docs/FEATURES.md) · [Архітектура](docs/ARCHITECTURE.md) · [Інформаційна архітектура](docs/INFORMATION_ARCHITECTURE.md) · [Довідник OPL](docs/OPL_LANGUAGE_V1.md) · [Формат UDRV](docs/UDRV_FORMAT_V1.md) · [Реліз](docs/RELEASE.md) · [Індекс документації](docs/README.md)

Ліцензія: [Apache-2.0](LICENSE).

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
