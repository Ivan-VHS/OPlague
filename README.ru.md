# OPlague — проверка оборудования и пакетов драйверов только для чтения

OPlague — локальная рабочая станция для инвентаризации Windows-устройств и офлайн-анализа пакетов драйверов. Она читает метаданные устройств и пакетов, сопоставляет hardware ID и создаёт отчёты с происхождением данных, не устанавливая и не изменяя драйверы.

## Детский отдел

OPlague показывает информацию об устройствах и пакетах драйверов. Это не установщик, не средство ремонта и не сертификатор совместимости.

## Сначала свидетельства — потом решения

- Инвентаризация Windows Plug-and-Play: идентификаторы, состояние и производитель.
- Офлайн-проверка INF, ZIP и UDRV с ограничениями для путей, записей, размера и сжатия.
- Сопоставление hardware ID создаёт кандидатов для проверки, а не сертификат совместимости.
- Evidence cases сохраняют упорядоченные JSON-записи с provenance и hash chain.
- Неизвестные значения telemetry остаются неизвестными.
- OPL описывает типизированные ограниченные сценарии инспекции и создания отчётов.

## Более безопасное исследование драйверов

OPlague не устанавливает, не удаляет, не включает, не отключает, не выгружает и не изменяет драйверы. Она не запускает payload пакетов, не загружает inspected DLL и не прошивает firmware. Импортированные файлы считаются недоверенными и обрабатываются с ресурсными ограничениями. Hash идентифицирует байты, но не является подписью издателя.

Живая Plug-and-Play инвентаризация доступна только в Windows. Офлайн-анализ файлов и отчётов работает на поддерживаемых desktop-платформах.

## Начало работы

**Требования:** Python 3.10+.

~~~sh
python oplague_app.py
~~~

Проверьте выбранный пакет UDRV:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

Сравнение evidence snapshot с пакетом:

~~~sh
python -m tools.rollback_evidence --snapshot path/to/before-change.snapshot.json --package archive/previous-driver.udrv
~~~

OPL-планы проверяются через python -m oplague.lang check examples/config-audit.opl и запускаются через python -m oplague.lang run examples/config-audit.opl. Офлайн-тесты: python -m unittest discover -s tests -v.

## Исследуйте среду

- [Матрица функций](docs/FEATURES.md) · [Архитектура](docs/ARCHITECTURE.md)
- [Формат UDRV](docs/UDRV_FORMAT_V1.md) · [Язык OPL](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md) · [Граф совместимости устройств](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [Мост GPU telemetry](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [Политика безопасности](SECURITY.md)

Текущие CI и Windows desktop badges показывают состояние workflow. В проверенном mainline запуске 2026-12-08 CI и desktop build завершились ошибкой, тогда как CodeQL прошёл успешно. Обновление скриншота также завершилось ошибкой.

## Принцип OPlague

Проверяйте локально. Сохраняйте provenance. Ограничивайте каждый parser. Отделяйте кандидатов от выводов. Не выполняйте изменения оборудования в инструменте инспекции.

Перед изменением parser, schema, matching или telemetry прочитайте [CONTRIBUTING.md](CONTRIBUTING.md). Лицензия OPlague — [Apache-2.0](LICENSE).