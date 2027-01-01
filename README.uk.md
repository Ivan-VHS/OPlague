<!-- OPlague README · Українська · top-tier repository identity v1 -->
<div align="center">
<img src="config/assets/screenshots/oplague-workbench.png" alt="OPlague desktop workbench screenshot" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague device and package evidence visual" width="49%" />
<img src="config/assets/ui/oplague-prism-route.svg" alt="OPlague inspection route visual" width="49%" />

# OPlague — середовище керування пристроями й драйверами Windows

**Перевіряйте пакети та сумісність. Застосовуйте лише свідомо дозволені й перевірені зміни.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows target" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-d4af37?style=for-the-badge" alt="Rust and Slint desktop" />
<img src="https://img.shields.io/badge/Packages-INF%20%7C%20ZIP%20%7C%20UDRV-171717?style=for-the-badge" alt="INF ZIP and UDRV packages" />
</div>

## Огляд

OPlague — робоче середовище для Windows, призначене для інвентаризації пристроїв, перевірки пакетів драйверів, аналізу сумісності та контрольованих операцій керування. Збір доказів у режимі читання відокремлено від дій, здатних змінити стан пристрою.

## Основні можливості

- Збір ідентифікаторів Plug-and-Play, стану та відомостей про виробника.
- Перевірка пакетів INF, ZIP і UDRV з обмеженнями шляхів, кількості записів, розміру та розпакування.
- Перевірка маніфестів, переліків файлів, заявлених розмірів, хешів і вибраних даних Authenticode.
- Порівняння нормалізованих апаратних ідентифікаторів із поданням кандидатів сумісності для людського перегляду.
- Збереження впорядкованих локальних записів доказів і підсумкових відбитків.
- Окремі дії PnP і сценарії підписаних INF лише через механізм керування Windows.

## Процес перевірки й авторизації

```text
Інвентаризація → обмежений розбір → перевірка цілісності → порівняння апаратних ідентифікаторів → огляд людиною → явне надання дозволу на дію.
```

## Швидкий старт

Основна ціль — Windows. Настільне середовище використовує Rust/Slint; для збирання робочого простору потрібен інструментарій Rust.

Запустіть настільне середовище:

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

## Межі безпеки та довіри

Перевірка не запускає вміст пакетів, не завантажує досліджувані DLL і не змінює стан пристрою. Збіг апаратного ідентифікатора є сигналом для перегляду, а не сертифікацією сумісності. Хеш ідентифікує байти, але не доводить особу видавця. Операції керування мають бути явними й авторизованими.

## Розподіл відповідальності

Reaper відповідає за політики застосунку, рішення робочого процесу та перевірки. Rust/Slint забезпечує нативну оболонку Windows і дозволену межу керування пристроями.

## Документація

- [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV package format](docs/UDRV_FORMAT_V1.md)
- [Red Sparrow safety guard](docs/RED_SPARROW_GUARD.md)
- [Unified project contract](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Security policy](docs/SECURITY.md)
- [Contributing](docs/CONTRIBUTING.md)
- [License](LICENSE)

## Збирання та перевірка

```bash
cargo build --workspace
cargo test --workspace
```

## Участь і ліцензія

Contributions should follow [CONTRIBUTING.md](docs/CONTRIBUTING.md). Report vulnerabilities using [SECURITY.md](docs/SECURITY.md). Licensing terms are in [LICENSE](LICENSE).

---

<sub>Maintained by [Ivan-VHS](https://github.com/Ivan-VHS). Device changes remain explicit, authorized and separate from read-only inspection.</sub>
