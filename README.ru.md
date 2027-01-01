<!-- OPlague README · ru · project maintainer: Ivan-VHS -->
<div align="center">
<img src="assets/screenshots/oplague-workbench.png" alt="Скриншот настольной среды OPlague" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="Визуализация проверки устройства и пакета OPlague" width="49%" />
<img src="assets/ui/oplague-prism-route.svg" alt="Схема маршрута проверки OPlague" width="49%" />

# OPlague — среда управления устройствами и драйверами Windows

**Проверяйте данные пакетов, анализируйте совместимость и применяйте только осознанные, аудируемые изменения.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-f0c94a?style=for-the-badge" alt="Rust and Slint" />
<img src="https://img.shields.io/badge/Native-Rust-171717?style=for-the-badge" alt="Rust workspace" />
<img src="https://img.shields.io/badge/README-4_languages-f0c94a?style=for-the-badge" alt="Four languages" />
</div>

## О проекте

OPlague — ориентированная на Windows среда для инвентаризации устройств, анализа пакетов драйверов, проверки совместимости и контролируемых операций управления. Проект разделяет сбор данных только для чтения и действия, способные изменить состояние устройства.

## Основные возможности

- Собирать идентификаторы Plug-and-Play, состояние устройств и сведения о производителе.
- Проверять INF-, ZIP- и UDRV-пакеты с ограничениями путей, количества записей, размеров и распаковки.
- Проверять манифесты, перечни файлов, заявленные размеры, хеши и отдельные данные Authenticode.
- Сопоставлять нормализованные аппаратные идентификаторы и формировать кандидатов совместимости для ручной проверки.
- Хранить упорядоченные локальные записи доказательств и сводные отпечатки.
- Поддерживать отдельные операции PnP и сценарии подписанных INF через механизм управления Windows.

## Процесс проверки

`Инвентаризация → ограниченный разбор → проверка целостности → сопоставление аппаратных идентификаторов → ручная оценка → отдельное разрешение управляющего действия.`

## Технологии

| Area | Details |
|---|---|
| Логика и сценарии | Reaper (.rpr) |
| Нативная оболочка | Rust / Slint |
| Нативная часть | Rust |
| Основная платформа | Windows |
| Форматы пакетов | INF, ZIP и UDRV |
| Доказательства | Манифесты, хеши и отдельные данные подписи |

## Быстрый старт

**Запуск нативной рабочей среды**

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

**Сборка и тестирование рабочего пространства Rust**

```bash
cargo build --workspace
cargo test --workspace
```

## Модель безопасности

Проверка не запускает содержимое пакета, не загружает анализируемые DLL и не меняет состояние устройства. Совпадение аппаратного ID — сигнал для проверки, а не сертификат совместимости. Хеш идентифицирует байты, но не является подписью издателя. Управляющие действия должны оставаться явными и авторизованными.

## Документация

- [Граф совместимости устройств](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [Формат пакетов UDRV](docs/UDRV_FORMAT_V1.md)
- [Защитный контур Red Sparrow](docs/RED_SPARROW_GUARD.md)
- [Единый контракт проекта](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Политика безопасности](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Лицензия](LICENSE)

## Ведущий проекта

[ Ivan-VHS ](https://github.com/Ivan-VHS)
