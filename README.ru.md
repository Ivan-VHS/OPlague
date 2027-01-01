<!-- OPlague README · Русский · top-tier repository identity v1 -->
<div align="center">
<img src="config/assets/screenshots/oplague-workbench.png" alt="OPlague desktop workbench screenshot" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague device and package evidence visual" width="49%" />
<img src="config/assets/ui/oplague-prism-route.svg" alt="OPlague inspection route visual" width="49%" />

# OPlague — среда управления устройствами и драйверами Windows

**Проверяйте пакеты и совместимость. Применяйте только осознанно разрешённые и проверенные изменения.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows target" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-d4af37?style=for-the-badge" alt="Rust and Slint desktop" />
<img src="https://img.shields.io/badge/Packages-INF%20%7C%20ZIP%20%7C%20UDRV-171717?style=for-the-badge" alt="INF ZIP and UDRV packages" />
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
