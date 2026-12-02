# OPlague

OPlague — локальна робоча станція для інвентаризації пристроїв Windows, read-only перевірки пакетів драйверів і аналізу доказів сумісності для інженерів підтримки та QA-команд.

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/dashboard.svg"><img src="assets/readme/dashboard-light.svg" alt="Огляд OPlague: пристрої Windows, обмежена перевірка пакетів і звіти про кандидатну сумісність" width="100%"></picture>

[![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&style=flat-square&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml) [![Останній коміт](https://img.shields.io/github/last-commit/Ivan-VHS/OPlague?style=flat-square)](https://github.com/Ivan-VHS/OPlague/commits/main) [![Apache-2.0](https://img.shields.io/github/license/Ivan-VHS/OPlague?style=flat-square)](LICENSE)

[Швидкий старт](#швидкий-старт) · [Знімки екрана](#знімки-екрана) · [Архітектура](#архітектура) · [План розвитку](#план-розвитку) · [Документація](docs/README.md)

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="Реальний знімок OPlague у Windows" width="100%"></a></p>
<p align="center"><sub>1920×1080 · Натисніть зображення, щоб відкрити оригінальний PNG.</sub></p>

Справжній скріншот запущеного desktop-застосунку OPlague, створений Windows packaging workflow. Банер і схема процесу — авторські SVG-ілюстрації; зображення інтерфейсу не генерувалося і не монтувалося.

### Архітектура одним поглядом

<p align="center"><img src="assets/readme/workflow.svg" alt="OPlague implemented data flow" width="100%"></p>

Реальний шлях: Windows PnP і вибрані користувачем файли → обмежена перевірка INF/ZIP → нормалізовані ID та хеші → звіт із кандидатними доказами.


[![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)  [![Docs checks](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/docs.yml?branch=main&label=Docs%20checks)](https://github.com/Ivan-VHS/OPlague/actions/workflows/docs.yml)  [![License](https://img.shields.io/github/license/Ivan-VHS/OPlague)](LICENSE)


> **Призначення:** OPlague — локальна read-only робоча станція для інвентаризації Windows Plug and Play, перегляду метаданих INF/ZIP-пакетів драйверів і порівняння доказів сумісності. Вона **не встановлює, не завантажує, не розпаковує та не змінює** вміст драйверів. Репозиторій не публікує hosted web demo, віддалений API чи production-сервіс керування пристроями. Документацію звірено з `main` **22.11.2026**.

## Призначення та межі

OPlague допомагає оператору переглянути записи пристроїв поточної машини, прочитати метадані пакета драйвера та порівняти нормалізовані апаратні ідентифікатори. Цільова аудиторія — інженери підтримки Windows, рев’юери апаратного забезпечення, QA та розробники, які досліджують вміст пакетів або докази сумісності.

Результат — запис доказів і список кандидатів, а не остаточний висновок щодо безпеки чи сумісності. Точний збіг hardware ID не доводить довіру до видавця, сумісність з ОС, придатність пристрою або безпечність встановлення. Розгортання драйверів не входить до функцій продукту.

### Реальні можливості робочої станції

| Напрям | Реалізована поведінка | Межа |
|---|---|---|
| Інвентаризація пристроїв | читає ідентичність Windows Plug and Play, статус, виробника та PNPDeviceID | збір живих даних доступний лише у Windows і лише для читання |
| Перевірка INF | читає вибрані метадані, оголошення hardware ID та цільову архітектуру | не виконує директиви INF |
| Перевірка ZIP | перевіряє шляхи, розмір, compression ratio, хеші та метадані INF | не розпаковує й не виконує payload |
| Перевірка PE/COFF | читає тип машини, optional header, секції, entry point і розташування certificate table | лише читання заголовків; без завантаження образу чи висновку про підпис |
| SPDX file inventory | створює детермінований SPDX 2.3-звіт файлів і хешів | без графа залежностей і висновків про ліцензії |
| Граф сумісності | формує кандидатні зв’язки за точними нормалізованими hardware ID | це лише кандидати; потрібна ручна перевірка |
| Metric Lab | порівнює введені користувачем нормалізовані профілі через weighted distance/variance | рекомендаційний аналіз, не вердикт щодо пристрою |
| UDRV v1 | перевіряє manifest, розміри та SHA-256 | перевірка цілісності, не автентифікація видавця |
| Звіти | формує структуровані докази, підсумки та fingerprints | без запису в систему й без встановлення драйверів |

У застосунку є чотири основні вкладки: **Devices**, **Package Inspection**, **Metric Lab** і **Compatibility Review**. Використовується єдина чорно-біло-жовта палітра DuckOS; налаштування руху містять Reduce Motion та Eco Visuals.

Скріншот нижче — знімок desktop-застосунку, а не браузерне прев’ю.

Локальний аналіз бінарних файлів та експорт інвентарю:

```sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
```

PE-перевірка читає лише заголовки. SPDX-звіт зберігає хеші, а неперевірені відомості про ліцензії позначає `NOASSERTION`.


## Пов’язаний продукт ОС: DuckOS

Сім застосунків Mora (Cockos, Kavun, Ka-bon, Gloverty, Po, Illidia та Unify) описані в окремому проєкті [DuckOS](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/PREINSTALLED_APPLICATIONS.md). Це рівень застосунків операційної системи, а не компонент OPlague. Цей репозиторій не заявляє про постачання цих застосунків або надання їхніх системних служб. Власні можливості та інтерфейси OPlague визначаються її вихідним кодом, тестами й версіонованими контрактами.

## Інтеграція з Reaper

## Політика виконання плагінів

Локальний plugin host тепер обмежує розмір вхідних і вихідних даних, конкурентний запуск та фіксує час виконання і стан обробників. Див. [політику виконання плагінів](docs/PLUGIN_EXECUTION_POLICY.md). Deadline для синхронних Python-обробників перевіряється після повернення й не є примусовим скасуванням.

OPlague може використовувати версійований C17 ABI Reaper для обмежених цілочисельних виразів над уже перевіреними даними. Це не передає Reaper керування драйверами, встановленням пакетів або висновками щодо сумісності.

Докладніше: [інтеграція Reaper](docs/REAPER_RUNTIME_INTEGRATION.md).

## Швидкий старт

Запуск застосунку:

~~~sh
python oplague_app.py
~~~

Перевірки та тести:

~~~sh
python -m compileall -q oplague_app.py oplage_app.py tests
python tools/validate_visual_canon.py ui_theme.py
python -m unittest discover -s tests -v
~~~

Інспекція локальних файлів:

~~~sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

## Можливості та межі

| Компонент | Реалізовано | Межа |
|---|---|---|
| Windows PnP | Читання ідентичності, статусу та PNPDeviceID | Лише Windows, read-only |
| INF / ZIP | Метадані, hardware ID, розміри, шляхи, коефіцієнт стиснення та хеші | Без виконання директив і розпакування payload |
| PE/COFF | Заголовки, секції, entry point і certificate-table location | Не завантажує образ і не оцінює довіру до підпису |
| SPDX | SPDX 2.3 file/hash inventory | Не виводить залежності чи ліцензійні висновки |
| Compatibility graph | Кандидати за точними нормалізованими hardware ID | Потрібна ручна перевірка |
| Metric Lab | Порівняння переданих нормалізованих профілів | Рекомендаційний аналіз |
| UDRV v1 | Manifest, розміри та SHA-256 | Цілісність не дорівнює автентифікації |
| Gaming Lab | Відновлювані power-plan сесії Windows і frametime/CSV аналіз | Без модифікації драйверів |

OPlague **не встановлює, не завантажує, не розпаковує та не змінює драйвери**. Hardware ID і хеші є доказами для перевірки, але не сертифікують сумісність, безпеку чи походження.

- [Індекс документації](docs/README.md) · [Інтеграція runtime Reaper](docs/REAPER_RUNTIME_INTEGRATION.md)
- [Інтеграція DuckOS та Mora](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/GAMING_PERFORMANCE_INTEGRATION.md)
- [Спільні стандарти екосистеми](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/SHARED_STANDARDS.md)
- [Сходи еволюції проєкту](docs/PROJECT_LADDER.md) · [Поточний рівень](.github/project-ladder.v1.json)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/workflow-dark.svg"><img src="assets/readme/workflow.svg" alt="Потік OPlague від Windows PnP і вибраних файлів до обмеженої інспекції та звіту" width="100%"></picture>

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="Реальний знімок Windows-робочої станції OPlague" width="100%"></a></p>
<sub>Справжній знімок Windows 1920×1080 зі workflow пакування. SVG вище — схема, а не скриншот.</sub>

## Архітектура та вхідні обмеження

~~~mermaid
flowchart LR
 A[Windows PnP або файл] --> B[Обмежений парсер]
 B --> C[Нормалізовані ID та хеші]
 C --> D[Порівняння кандидатів]
 D --> E[Звіт доказів]
~~~

| Вхід | Ліміт |
|---|---:|
| INF / ZIP | 512 MiB |
| ZIP entries | 10 000 |
| Розпакований ZIP | 2 GiB |
| Окремий INF | 2 MiB |
| ZIP ratio | 200:1 |
| UDRV manifest / entries | 4 MiB / 10 000 |

## Сумісність

| Платформа | Підтримуваний сценарій |
|---|---|
| Windows | Desktop UI, живий PnP, інспекція пакетів, gaming sessions |
| Linux | Запуск із вихідного коду та аналіз збережених даних; без live Windows PnP |
| macOS | Аналіз збережених даних; системна інтеграція не заявлена |
| Python | 3.10+ |

## План розвитку

- [x] Read-only PnP та обмежена інспекція INF/ZIP.
- [x] PE/COFF headers, SPDX file inventory та UDRV v1.
- [x] Кандидатний граф сумісності з ручною перевіркою.
- [x] Відновлювані power sessions Windows.
- [ ] Розширювати перевірку довіри лише з незалежними доказами, тестами й явним рішенням оператора.

Дивіться [документацію](docs/README.md), [архітектуру](docs/ARCHITECTURE.md), [CONTRIBUTING](CONTRIBUTING.md) та [issues](https://github.com/Ivan-VHS/OPlague/issues). Ліцензія: Apache-2.0.
