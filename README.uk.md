<!-- OPlague README · uk · project maintainer: Ivan-VHS -->
<div align="center">
<img src="assets/screenshots/oplague-workbench.png" alt="Знімок настільного середовища OPlague" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="Візуалізація перевірки пристрою та пакета OPlague" width="49%" />
<img src="assets/ui/oplague-prism-route.svg" alt="Схема маршруту перевірки OPlague" width="49%" />

# OPlague — середовище керування пристроями й драйверами Windows

**Перевіряйте дані пакетів, аналізуйте сумісність і застосовуйте лише свідомі, аудитовані зміни.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-f0c94a?style=for-the-badge" alt="Rust and Slint" />
<img src="https://img.shields.io/badge/Native-Rust-171717?style=for-the-badge" alt="Rust workspace" />
<img src="https://img.shields.io/badge/README-4_languages-f0c94a?style=for-the-badge" alt="Four languages" />
</div>

## Про проєкт

OPlague — орієнтоване на Windows середовище для інвентаризації пристроїв, аналізу пакетів драйверів, перевірки сумісності та контрольованих операцій керування. Проєкт розділяє збирання даних лише для читання та дії, здатні змінити стан пристрою.

## Основні можливості

- Збирати ідентифікатори Plug-and-Play, стан пристроїв і відомості про виробника.
- Перевіряти INF-, ZIP- та UDRV-пакети з обмеженнями шляхів, кількості записів, розмірів і розпакування.
- Перевіряти маніфести, переліки файлів, заявлені розміри, хеші та окремі дані Authenticode.
- Зіставляти нормалізовані апаратні ідентифікатори й формувати кандидатів сумісності для ручної перевірки.
- Зберігати впорядковані локальні записи доказів і підсумкові відбитки.
- Підтримувати окремі операції PnP і сценарії підписаних INF через механізм керування Windows.

## Процес перевірки

`Інвентаризація → обмежений розбір → перевірка цілісності → зіставлення апаратних ідентифікаторів → ручна оцінка → окремий дозвіл керувальної дії.`

## Технології

| Area | Details |
|---|---|
| Логіка та сценарії | Reaper (.rpr) |
| Нативна оболонка | Rust / Slint |
| Нативна частина | Rust |
| Основна платформа | Windows |
| Формати пакетів | INF, ZIP та UDRV |
| Докази | Маніфести, хеші та окремі дані підпису |

## Швидкий старт

**Запуск нативного робочого середовища**

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

**Збирання й тестування робочого простору Rust**

```bash
cargo build --workspace
cargo test --workspace
```

## Модель безпеки

Перевірка не запускає вміст пакета, не завантажує DLL, що аналізуються, і не змінює стан пристрою. Збіг апаратного ID — сигнал для перевірки, а не сертифікат сумісності. Хеш ідентифікує байти, але не є підписом видавця. Керувальні дії мають залишатися явними й авторизованими.

## Документація

- [Граф сумісності пристроїв](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [Формат пакетів UDRV](docs/UDRV_FORMAT_V1.md)
- [Захисний контур Red Sparrow](docs/RED_SPARROW_GUARD.md)
- [Єдиний контракт проєкту](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Політика безпеки](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Ліцензія](LICENSE)

## Керівник проєкту

[ Ivan-VHS ](https://github.com/Ivan-VHS)
