# OPlague Imperial Blue — Design System

## 1. Цветовая система

OPlague использует фиксированную пятицветную палитру. Она применяется к оболочке Workbench, навигации, панелям, кнопкам и Control Center. Палитра не переопределяет цвета импортированных материалов, измерений и технических доказательств.

| Цвет | HEX | Основное назначение |
|---|---|---|
| Imperial Blue | `#0A2463` | Структура, навигация, главные действия и выбранные элементы |
| Strawberry Red | `#FB3640` | Маркер ошибки, опасная граница и destructive outline |
| Charcoal | `#605F5E` | Основной текст, вторичный текст и структурные границы |
| Cerulean | `#247BA0` | Focus ring, вторичный акцент и активная обводка |
| Alabaster Grey | `#E2E2E2` | Рабочий фон, панели и текст на Imperial Blue |

Машиночитаемый источник: [`oplague-imperial-blue.v1.json`](../design-system/oplague-imperial-blue.v1.json). CSS и Qt адаптеры находятся рядом с ним.

## 2. Семантическое применение

- Холст и рабочие поверхности — Alabaster Grey; карточки отделяются Charcoal-границей и интервалами, а не дополнительными оттенками.
- Шапка и боковая навигация — Imperial Blue с Alabaster Grey текстом.
- Основная кнопка — Imperial Blue с Alabaster Grey текстом. При наведении она инвертируется в Alabaster Grey с Imperial Blue текстом и Cerulean границей.
- Выбранный пункт навигации — Alabaster Grey на Imperial Blue области с текстом Imperial Blue.
- Cerulean используется для рамки фокуса и вторичных границ, но не как мелкий текст на светлом фоне.
- Strawberry Red используется как маркер, иконка или outline. Красная заливка с текстом запрещена для этой палитры.

## 3. Контраст и доступность

Относительные коэффициенты контраста рассчитаны по WCAG:

| Пара | Контраст | Применение |
|---|---:|---|
| Imperial Blue / Alabaster Grey | 11.22:1 | обычный текст и интерфейс |
| Charcoal / Alabaster Grey | 4.92:1 | обычный текст и вторичные подписи |
| Cerulean / Alabaster Grey | 3.67:1 | фокус и графические границы, не мелкий текст |
| Strawberry Red / Alabaster Grey | 2.84:1 | только графический маркер/outline |
| Strawberry Red / Imperial Blue | 3.95:1 | только крупный графический сигнал |

Клавиатурный focus остаётся видимым и не подменяется hover. Цвет никогда не является единственным способом передачи статуса: подпись и пиктограмма обязательны. Строки UNKNOWN, UNSUPPORTED, PARTIAL, INVALID и VERIFIED сохраняют собственную семантику.

## 4. Геометрия и типографика

- Базовая шкала отступов: 4, 8, 12, 16, 24, 32 и 48 logical px.
- Минимальная интерактивная область: 44×44 logical px.
- UI-шрифт: Segoe UI Variable на Windows, затем Inter/Noto Sans и системный fallback.
- Технические идентификаторы, версии, хеши и пути используют моноширинный шрифт.
- Скругления и визуальные эффекты сдержанные; важнее читаемая иерархия инвентаризации, источников и доказательств.

## 5. Статусы, данные и границы продукта

- VERIFIED, WARNING, ERROR, UNKNOWN и UNSUPPORTED всегда имеют текстовую метку и соответствующую форму/иконку.
- Strawberry Red не делает вывод об угрозе сам по себе: это только визуальный маркер уже определённого состояния.
- Цвета измерений, технических графиков, спектров, импортированных изображений и пользовательских данных не перекрашиваются ради брендинга.
- OPlague не является глобально read-only продуктом. Эта нативная Slint-поверхность в текущей сборке показывает не изменяющую систему инвентаризацию/инспекцию и существующий локальный экспорт снимка. Квалифицированный broker для привилегированных операций с драйверами/устройствами в этой сборке не подключён; интерфейс не должен выдавать такой backend за доступный.
- Native Slint Desktop, Python/Tk Workbench и Control Center используют один и тот же смысловой порядок пяти цветов.


## Cross-repository visual system

The current consolidated design contract is [OPlague Ecosystem Visual Synthesis v2](uiux/OPLAGUE_ECOSYSTEM_VISUAL_SYNTHESIS_V2.md). It draws reusable composition and geometry from all ten accessible portfolio repositories while keeping OPlague's exact five-color palette and hardware-evidence semantics.

## Prism Field graphical layer

OPlague adopts a product-specific adaptation of KUNGEN v3's structural graphics: axis, 45° direction, point route, measured ground line, flat facets and negative space. The seven-field editorial sequence is mapped to focus, context, passport, route, method, check and continuation. KUNGEN's logos, colors, martial-arts diagrams and curriculum assets are not imported. See [OPlague Prism Field v1](uiux/OPLAGUE_PRISM_FIELD_V1.md).
