# OPlague — перевірка обладнання та пакетів драйверів лише для читання

OPlague — локальна робоча станція для інвентаризації Windows-пристроїв і офлайн-аналізу пакетів драйверів. Вона читає метадані пристроїв та пакетів, зіставляє hardware ID і створює звіти з походженням даних, не встановлюючи й не змінюючи драйвери.

## Дитячий куточок

OPlague показує інформацію про пристрої та пакети драйверів. Це не інсталятор, не засіб ремонту і не сертифікатор сумісності.

## Спочатку свідчення — потім рішення

- Інвентаризація Windows Plug-and-Play: ідентифікатори, стан і виробник.
- Офлайн-перевірка INF, ZIP і UDRV з обмеженнями для шляхів, записів, розміру та стиснення.
- Порівняння hardware ID створює кандидатів для перевірки, а не сертифікат сумісності.
- Evidence cases зберігають впорядковані JSON-записи з provenance та hash chain.
- Невідомі telemetry значення залишаються невідомими.
- OPL описує типізовані обмежені сценарії інспекції та створення звітів.

## Безпечніший спосіб досліджувати драйвери

OPlague не встановлює, не видаляє, не вмикає, не вимикає, не вивантажує і не змінює драйвери. Вона не запускає payload пакетів, не завантажує inspected DLL і не прошиває firmware. Імпортовані файли вважаються недовіреними та обробляються з ресурсними обмеженнями. Hash ідентифікує байти, але не є підписом видавця.

Жива Plug-and-Play інвентаризація доступна лише у Windows. Офлайн-аналіз файлів і звітів працює на підтримуваних desktop-платформах.

## Початок роботи

**Вимоги:** Python 3.10+.

~~~sh
python oplague_app.py
~~~

Перевірте вибраний пакет UDRV:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

Порівняння evidence snapshot із пакетом:

~~~sh
python -m tools.rollback_evidence --snapshot path/to/before-change.snapshot.json --package archive/previous-driver.udrv
~~~

OPL-плани перевіряються через python -m oplague.lang check examples/config-audit.opl та запускаються через python -m oplague.lang run examples/config-audit.opl. Офлайн-тести: python -m unittest discover -s tests -v.

## Досліджуйте робоче середовище

- [Матриця функцій](docs/FEATURES.md) · [Архітектура](docs/ARCHITECTURE.md)
- [Формат UDRV](docs/UDRV_FORMAT_V1.md) · [Мова OPL](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md) · [Граф сумісності пристроїв](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [Міст GPU telemetry](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [Політика безпеки](SECURITY.md)

Поточні CI та Windows desktop badges показують стан workflow. У перевіреному mainline запуску 2026-12-08 CI і desktop build завершилися помилкою, тоді як CodeQL пройшов успішно. Оновлення скриншота також не завершилося успішно.

## Принцип OPlague

Перевіряйте локально. Зберігайте provenance. Обмежуйте кожен parser. Відокремлюйте кандидатів від висновків. Не виконуйте змін обладнання в інструменті інспекції.

Перед зміною parser, schema, matching або telemetry прочитайте [CONTRIBUTING.md](CONTRIBUTING.md). Ліцензія OPlague — [Apache-2.0](LICENSE).