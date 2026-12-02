# OPlague

OPlague — локальная рабочая станция для инвентаризации устройств Windows, read-only проверки пакетов драйверов и анализа доказательств совместимости для инженеров поддержки и QA-команд.

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/dashboard.svg"><img src="assets/readme/dashboard-light.svg" alt="Обзор OPlague: устройства Windows, ограниченная проверка пакетов и отчёты о кандидатной совместимости" width="100%"></picture>

[![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&style=flat-square&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml) [![Последний коммит](https://img.shields.io/github/last-commit/Ivan-VHS/OPlague?style=flat-square)](https://github.com/Ivan-VHS/OPlague/commits/main) [![Apache-2.0](https://img.shields.io/github/license/Ivan-VHS/OPlague?style=flat-square)](LICENSE)

[Быстрый старт](#быстрый-старт) · [Скриншоты](#скриншоты) · [Архитектура](#архитектура) · [План развития](#план-развития) · [Документация](docs/README.md)

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="Реальный снимок OPlague в Windows" width="100%"></a></p>
<p align="center"><sub>1920×1080 · Нажмите на изображение, чтобы открыть исходный PNG.</sub></p>

Настоящий скриншот запущенного desktop-приложения OPlague, созданный Windows packaging workflow. Баннер и схема процесса — авторские SVG-иллюстрации; изображение интерфейса не генерировалось и не компоновалось.

### Архитектура с первого взгляда

<p align="center"><img src="assets/readme/workflow.svg" alt="OPlague implemented data flow" width="100%"></p>

Реальный путь: Windows PnP и выбранные пользователем файлы → ограниченная проверка INF/ZIP → нормализованные ID и хеши → отчёт с кандидатными доказательствами.


[![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)  [![Docs checks](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/docs.yml?branch=main&label=Docs%20checks)](https://github.com/Ivan-VHS/OPlague/actions/workflows/docs.yml)  [![License](https://img.shields.io/github/license/Ivan-VHS/OPlague)](LICENSE)


> **Назначение:** OPlague — локальная read-only рабочая станция для инвентаризации Windows Plug and Play, просмотра метаданных INF/ZIP-пакетов драйверов и сравнения доказательств совместимости. Она **не устанавливает, не загружает, не распаковывает и не изменяет** содержимое драйверов. Репозиторий не публикует hosted web demo, удалённый API или production-сервис управления устройствами. Документация сверена с `main` **22.11.2026**.

## Назначение и границы

OPlague помогает оператору просматривать записи устройств текущей машины, читать метаданные пакетов драйверов и сравнивать нормализованные аппаратные идентификаторы. Целевая аудитория — инженеры поддержки Windows, ревьюеры оборудования, QA и разработчики, исследующие содержимое пакетов или доказательства совместимости.

Результат — запись доказательств и список кандидатов, а не окончательный вывод о безопасности или совместимости. Точное совпадение hardware ID не доказывает доверие к издателю, совместимость с ОС, пригодность устройства или безопасность установки. Развёртывание драйверов не входит в продукт.

### Реальные возможности рабочей станции

| Область | Реализованное поведение | Граница |
|---|---|---|
| Инвентаризация устройств | читает идентичность Windows Plug and Play, статус, производителя и PNPDeviceID | live-сбор доступен только в Windows и только для чтения |
| Проверка INF | читает выбранные метаданные, объявления hardware ID и целевую архитектуру | не выполняет директивы INF |
| Проверка ZIP | проверяет пути, размеры, compression ratio, хеши и метаданные INF | не распаковывает и не выполняет payload |
| Проверка PE/COFF | читает тип машины, optional header, секции, entry point и расположение certificate table | только чтение заголовков; без загрузки образа и вывода о подписи |
| SPDX file inventory | создаёт детерминированный SPDX 2.3-отчёт файлов и хешей | без графа зависимостей и выводов о лицензии |
| Граф совместимости | формирует кандидатные связи по точным нормализованным hardware ID | только кандидаты; требуется ручная проверка |
| Metric Lab | сравнивает введённые пользователем нормализованные профили через weighted distance/variance | рекомендательный анализ, не вердикт по устройству |
| UDRV v1 | проверяет manifest, размеры и SHA-256 | проверка целостности, не аутентификация издателя |
| Отчёты | формирует структурированные доказательства, итоги и fingerprints | без записи в систему и установки драйверов |

В приложении четыре основные вкладки: **Devices**, **Package Inspection**, **Metric Lab** и **Compatibility Review**. Используется единая чёрно-бело-жёлтая палитра DuckOS; настройки движения включают Reduce Motion и Eco Visuals.

Скриншот ниже — снимок desktop-приложения, а не браузерное превью.

Локальный анализ бинарных файлов и экспорт инвентаря:

```sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
```

PE-проверка читает только заголовки. SPDX-отчёт сохраняет хеши, а непроверенные сведения о лицензии помечает `NOASSERTION`.


## Связанный продукт ОС: DuckOS

Семиприложенческий набор Mora (Cockos, Kavun, Ka-bon, Gloverty, Po, Illidia и Unify) описан в отдельном проекте [DuckOS](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/PREINSTALLED_APPLICATIONS.md). Это уровень приложений операционной системы, а не компонент OPlague. Этот репозиторий не заявляет о поставке этих приложений или предоставлении их системных служб. Собственные возможности и интерфейсы OPlague определяются исходным кодом, тестами и версионируемыми контрактами.

## Интеграция с Reaper

## Политика выполнения плагинов

Локальный plugin host теперь ограничивает размер входных и выходных данных, конкурентный запуск и фиксирует время выполнения и состояние обработчиков. См. [политику выполнения плагинов](docs/PLUGIN_EXECUTION_POLICY.md). Deadline для синхронных Python-обработчиков проверяется после возврата и не является принудительной отменой.

OPlague может использовать версионированный C17 ABI Reaper для ограниченных целочисленных выражений над уже проверенными данными. Это не передаёт Reaper управление драйверами, установкой пакетов или выводами о совместимости.

Подробности: [интеграция Reaper](docs/REAPER_RUNTIME_INTEGRATION.md).

## Быстрый старт

Запуск:

~~~sh
python oplague_app.py
~~~

Проверки и тесты:

~~~sh
python -m compileall -q oplague_app.py oplage_app.py tests
python tools/validate_visual_canon.py ui_theme.py
python -m unittest discover -s tests -v
python tools/red_sparrow_guard.py
python tools/beelzebul.py
```

Проверка файлов:

~~~sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

## Возможности и границы

| Компонент | Реализовано | Граница |
|---|---|---|
| Windows PnP | Чтение identity, статуса и PNPDeviceID | Только Windows, read-only |
| INF / ZIP | Метаданные, hardware ID, размеры, пути, compression ratio и хеши | Без запуска директив и распаковки payload |
| PE/COFF | Заголовки, секции, entry point и certificate-table location | Без загрузки образа и verdict подписи |
| SPDX | SPDX 2.3 file/hash inventory | Без выводов о зависимостях или лицензиях |
| Compatibility graph | Кандидаты по точным normalized hardware ID | Нужна ручная проверка |
| Metric Lab | Сравнение переданных normalized profiles | Рекомендательная аналитика |
| UDRV v1 | Manifest, размеры и SHA-256 | Целостность не равна аутентификации |
| Gaming Lab | Восстанавливаемые power-plan сессии Windows и frametime/CSV | Без модификации драйверов |

OPlague **не устанавливает, не загружает, не распаковывает и не меняет драйверы**. Hardware ID и хеши — доказательства для проверки, но не подтверждение совместимости, безопасности или происхождения.

- [Индекс документации](docs/README.md) · [Интеграция runtime Reaper](docs/REAPER_RUNTIME_INTEGRATION.md)
- [Интеграция DuckOS и Mora](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/GAMING_PERFORMANCE_INTEGRATION.md)
- [Общие стандарты экосистемы](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/SHARED_STANDARDS.md)
- [Лестница эволюции проекта](docs/PROJECT_LADDER.md) · [Текущий уровень](.github/project-ladder.v1.json)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/workflow-dark.svg"><img src="assets/readme/workflow.svg" alt="Поток OPlague от Windows PnP и выбранных файлов к ограниченной проверке и отчёту" width="100%"></picture>

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="Реальный снимок Windows-рабочей станции OPlague" width="100%"></a></p>
<sub>Настоящий снимок Windows 1920×1080 из workflow упаковки. SVG выше — схема, не скриншот.</sub>

## Архитектура и лимиты

~~~mermaid
flowchart LR
 A[Windows PnP или файл] --> B[Ограниченный парсер]
 B --> C[Нормализованные ID и хеши]
 C --> D[Сравнение кандидатов]
 D --> E[Отчёт доказательств]
~~~

| Вход | Лимит |
|---|---:|
| INF / ZIP | 512 MiB |
| ZIP entries | 10 000 |
| Распакованный ZIP | 2 GiB |
| Отдельный INF | 2 MiB |
| ZIP ratio | 200:1 |
| UDRV manifest / entries | 4 MiB / 10 000 |

## Совместимость

| Платформа | Поддерживаемый сценарий |
|---|---|
| Windows | Desktop UI, PnP, инспекция пакетов, gaming sessions |
| Linux | Исходники и сохранённые данные; без live Windows PnP |
| macOS | Анализ сохранённых данных; системная интеграция не заявлена |
| Python | 3.10+ |

## План развития

- [x] Read-only PnP и ограниченная INF/ZIP инспекция.
- [x] PE/COFF headers, SPDX file inventory и UDRV v1.
- [x] Кандидатный compatibility graph с ручной проверкой.
- [x] Восстанавливаемые Windows power sessions.
- [ ] Расширять trust verification только с независимыми доказательствами и тестами.

См. [документацию](docs/README.md), [архитектуру](docs/ARCHITECTURE.md), [CONTRIBUTING](CONTRIBUTING.md), [issues](https://github.com/Ivan-VHS/OPlague/issues). Лицензия: Apache-2.0.
