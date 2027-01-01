<!-- OPlague README · Українська · top-tier repository identity v1 -->
<!-- OPlague / editorial README identity 2027 -->
<div align="center">
<img src="docs/brand/readme-cover-2027.svg" alt="OPlague editorial identity cover" width="100%" />
<h1>OPlague — середовище керування пристроями й драйверами Windows</h1>
<p><strong>Перевіряйте пакети та сумісність. Застосовуйте лише свідомо дозволені й перевірені зміни.</strong></p>
<p><a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.zh-CN.md">简体中文</a></p>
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

## Візуальна айдентика та докази

Обкладинка є редакційним бренд-матеріалом, а не скриншотом продукту. Наявні векторні прев’ю вважаються дизайн- або процесними ілюстраціями, а не доказом роботи програми. Справжній екран OPlague має походити з конкретної збірки Windows і містити посилання на коміт, конфігурацію збірки та умови захоплення.

---

> 先审证据，再动设备。
