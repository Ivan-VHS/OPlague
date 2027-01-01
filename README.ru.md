<!-- OPlague README · Русский · top-tier repository identity v1 -->
<!-- OPlague / editorial README identity 2027 -->
<div align="center">
<img src="docs/brand/readme-cover-2027.svg" alt="OPlague editorial identity cover" width="100%" />
<h1>OPlague — среда управления устройствами и драйверами Windows</h1>
<p><strong>Проверяйте пакеты и совместимость. Применяйте только осознанно разрешённые и проверенные изменения.</strong></p>
<p><a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.zh-CN.md">简体中文</a></p>
</div>

## Обзор

OPlague — ориентированная на Windows среда для инвентаризации устройств, проверки пакетов драйверов, анализа совместимости и контролируемых операций управления. Сбор доказательств в режиме чтения отделён от действий, способных изменить состояние устройства.

## Основные возможности

- Сбор идентификаторов Plug-and-Play, состояния и сведений о производителе.
- Проверка пакетов INF, ZIP и UDRV с ограничениями путей, числа записей, размера и распаковки.
- Проверка манифестов, перечней файлов, заявленных размеров, хешей и выбранных данных Authenticode.
- Сопоставление нормализованных аппаратных идентификаторов с выдачей кандидатов совместимости для проверки человеком.
- Хранение упорядоченных локальных записей доказательств и итоговых отпечатков.
- Отдельные действия PnP и сценарии подписанных INF только через механизм управления Windows.

## Процесс проверки и авторизации

```text
Инвентаризация → ограниченный разбор → проверка целостности → сопоставление аппаратных идентификаторов → проверка человеком → явное разрешение действия.
```

## Быстрый старт

Основная целевая платформа — Windows. Настольная среда использует Rust/Slint; для сборки рабочего пространства требуется инструментарий Rust.

Запустите настольную среду:

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

## Границы безопасности и доверия

Проверка не запускает содержимое пакетов, не загружает исследуемые DLL и не меняет состояние устройства. Совпадение аппаратного идентификатора — сигнал для проверки, а не сертификат совместимости. Хеш идентифицирует байты, но не подтверждает издателя. Операции управления должны быть явными и авторизованными.

## Распределение ответственности

Reaper отвечает за политику приложения, решения рабочего процесса и проверки. Rust/Slint предоставляет нативную оболочку Windows и разрешённую границу управления устройствами.

## Документация

- [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV package format](docs/UDRV_FORMAT_V1.md)
- [Red Sparrow safety guard](docs/RED_SPARROW_GUARD.md)
- [Unified project contract](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Security policy](docs/SECURITY.md)
- [Contributing](docs/CONTRIBUTING.md)
- [License](LICENSE)

## Сборка и проверка

```bash
cargo build --workspace
cargo test --workspace
```

## Участие и лицензия

Contributions should follow [CONTRIBUTING.md](docs/CONTRIBUTING.md). Report vulnerabilities using [SECURITY.md](docs/SECURITY.md). Licensing terms are in [LICENSE](LICENSE).

---

<sub>Maintained by [Ivan-VHS](https://github.com/Ivan-VHS). Device changes remain explicit, authorized and separate from read-only inspection.</sub>

## Визуальная айдентика и доказательства

Обложка — редакционный бренд-материал, а не скриншот продукта. Существующие векторные превью рассматриваются как иллюстрации дизайна или процесса, а не как доказательство работы программы. Настоящий экран OPlague должен быть снят с конкретной сборки Windows и сопровождаться коммитом, конфигурацией сборки и условиями захвата.

---

> 先审证据，再动设备。
