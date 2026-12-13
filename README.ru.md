# OPlague

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проект входит в инженерный портфель с общей визуальной оболочкой; режим OPlague только для чтения, модель доказательств и технические границы остаются определяющими. [Стандарт портфельного бренда](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

**Инструмент read-only инвентаризации оборудования и анализа пакетов драйверов.**

OPlague собирает локальные сведения об устройствах, анализирует выбранные файлы пакетов драйверов и формирует отчёты с указанием происхождения данных. Инструмент не устанавливает, не загружает и не изменяет драйверы.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## Основные сценарии

- Инвентаризация Windows Plug-and-Play: идентификаторы, состояние и сведения о производителе.
- Ограниченный разбор INF, ZIP и UDRV.
- Сопоставление нормализованных hardware ID с формированием кандидатов для ручной проверки.
- Инспекция выбранных метаданных Authenticode.
- Сохранение упорядоченных локальных JSON-свидетельств.
- Проверка и запуск ограниченных OPL-планов инспекции.

## Возможности и ограничения

| Компонент | Назначение | Чего не доказывает |
|---|---|---|
| Инвентаризация устройств | Метаданные Windows PnP | Исправность драйвера |
| Анализ пакетов | Ограничения путей, записей, размеров, хешей и метаданных | Отсутствие вредоносного ПО или гарантию безопасности |
| Подписи | Метаданные подписи, издателя и времени | Безопасность подписанного драйвера |
| Hardware-ID matching | Точные нормализованные идентификаторы | Полную совместимость устройства |
| UDRV v1 | Версионированный манифест и целостность файлов | Установку или загрузку драйвера |
| OPL v1 | Типизированные ограниченные read-only планы | Произвольное исполнение кода хоста |
| Evidence Case v1 | Локальные JSON-записи и append-only hash chain | Цифровую подпись или неотказуемость |
| Rust desktop | Slint-интерфейс инвентаризации | Полный паритет с Python-инструментами |

Живой сбор Plug-and-Play доступен только в Windows. Офлайн-анализ файлов и сохранённых отчётов рассчитан на поддерживаемые хосты. Импортированные файлы считаются недоверенными и обрабатываются с ограничениями ресурсов.

OPlague не устанавливает, не удаляет, не включает, не отключает и не изменяет драйверы; не прошивает firmware; не запускает payload пакетов и не загружает проверяемые DLL. Хеш идентифицирует байты, но не является подписью издателя.

## Запуск Python workbench

Требуется Python 3.10+.

~~~sh
python oplague_app.py
~~~

Инспекция пакета UDRV с выводом JSON:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

Проверка и запуск примера OPL:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

Тесты Python:

~~~sh
python -m unittest discover -s tests -v
~~~

## Сборка Rust workspace

Требуются Rust 1.85+ и Cargo.

~~~sh
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
~~~

Workspace использует Rust edition 2024 и запрещает unsafe Rust в его crates. Slint desktop — отдельная поверхность приложения; она не делает Windows-only инвентаризацию переносимой.

## Работа со свидетельствами

Перед выводами проверяйте источник, предупреждения парсера, неизвестные поля и ограничения ресурсов. Совпадение hardware ID — кандидат для анализа, а не решение о совместимости. Hash chain связывает целостность записей, но не заменяет цифровую подпись.

## Документация и лицензия

- [Архитектура](docs/ARCHITECTURE.md)
- [Матрица функций](docs/FEATURES.md)
- [Формат UDRV v1](docs/UDRV_FORMAT_V1.md)
- [Язык OPL](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md)
- [Безопасность](SECURITY.md)
- [Участие](CONTRIBUTING.md)

Лицензия: [Apache-2.0](LICENSE).

## Материалы для новых участников

- [Начало работы](GETTING_STARTED.ru.md)
- [Частые вопросы](FAQ.ru.md)
