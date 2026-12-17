# OPlague

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проєкт є частиною інженерного портфеля зі спільною візуальною оболонкою; режим OPlague лише для читання, модель доказів і технічні межі залишаються визначальними. [Стандарт бренду портфеля](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

**Read-only інвентаризація обладнання та аналіз пакетів драйверів.**

OPlague збирає локальні відомості про пристрої, аналізує вибрані файли пакетів драйверів і формує звіти з походженням даних. Інструмент не встановлює, не завантажує й не змінює драйвери.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## Основні сценарії

- Інвентаризація Windows Plug-and-Play: ідентифікатори, стан і дані виробника.
- Обмежений розбір INF, ZIP та UDRV.
- Зіставлення нормалізованих hardware ID із формуванням кандидатів для ручної перевірки.
- Інспекція вибраних метаданих Authenticode.
- Збереження впорядкованих локальних JSON-свідчень.
- Перевірка й запуск обмежених OPL-планів інспекції.

## Можливості та обмеження

| Компонент | Призначення | Чого не доводить |
|---|---|---|
| Інвентаризація пристроїв | Метадані Windows PnP | Справність драйвера |
| Аналіз пакетів | Обмеження шляхів, записів, розмірів, хешів і метаданих | Відсутність malware або гарантію безпеки |
| Підписи | Метадані підпису, видавця й часу | Безпечність підписаного драйвера |
| Hardware-ID matching | Точні нормалізовані ідентифікатори | Повну сумісність пристрою |
| UDRV v1 | Версіонований маніфест і цілісність файлів | Встановлення або завантаження драйвера |
| OPL v1 | Типізовані обмежені read-only плани | Довільне виконання коду хоста |
| Evidence Case v1 | Локальні JSON-записи й append-only hash chain | Цифровий підпис або невідмовність |
| Rust desktop | Slint-інтерфейс інвентаризації | Повний паритет із Python-інструментами |

Живий збір Plug-and-Play доступний лише у Windows. Офлайн-аналіз файлів і збережених звітів призначений для підтримуваних хостів. Імпортовані файли вважаються недовіреними й обробляються з ресурсними обмеженнями.

OPlague не встановлює, не видаляє, не вмикає, не вимикає й не змінює драйвери; не прошиває firmware; не запускає payload пакетів і не завантажує перевірювані DLL. Хеш ідентифікує байти, але не є підписом видавця.

## Запуск Python workbench

Потрібен Python 3.10+.

~~~sh
python oplague_app.py
~~~

Інспекція пакета UDRV із JSON-виводом:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

Перевірка й запуск прикладу OPL:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

Тести Python:

~~~sh
python -m unittest discover -s tests -v
~~~

## Збирання Rust workspace

Потрібні Rust 1.85+ і Cargo.

~~~sh
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
~~~

Workspace використовує Rust edition 2024 і забороняє unsafe Rust у своїх crates. Slint desktop — окрема поверхня застосунку; вона не робить Windows-only інвентаризацію переносною.

## Робота зі свідченнями

Перед висновками перевіряйте джерело, попередження парсера, невідомі поля й обмеження ресурсів. Збіг hardware ID є кандидатом для аналізу, а не рішенням про сумісність. Hash chain пов’язує цілісність записів, але не замінює цифровий підпис.

## Документація та ліцензія

- [Архітектура](docs/ARCHITECTURE.md)
- [Матриця функцій](docs/FEATURES.md)
- [Формат UDRV v1](docs/UDRV_FORMAT_V1.md)
- [Мова OPL](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md)
- [Безпека](SECURITY.md)
- [Участь](CONTRIBUTING.md)

Ліцензія: [Apache-2.0](LICENSE).

## Матеріали для нових учасників

- [Початок роботи](GETTING_STARTED.uk.md)
- [Поширені запитання](FAQ.uk.md)
