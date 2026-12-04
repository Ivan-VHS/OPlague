# Tri-Color Duck UI — Design System

## 1. Визуальная идея

Tri-Color Duck UI — чистый инженерный интерфейс с образом белой утки, синим контуром и красным клювом. Утка — навигационная метафора и помощник диагностики, но не источник фиктивной телеметрии.

Правило распределения базовых цветов: примерно 65% светлые поверхности, 25% синий для структуры и активного состояния, 10% красный для ошибок/опасных действий. Доли ориентировочные.

## 2. Цветовые токены

| Token | Value | Использование |
|---|---|---|
| canvas-primary | #FFFFFF | основная рабочая поверхность |
| surface-porcelain | #F4F7FB | sidebar, панели, карточки |
| border-feather | #DCE5F2 | разделители |
| brand-cobalt | #0052CC | активная навигация, primary action |
| text-primary | #0A1F44 | основной текст |
| text-secondary | #4A6085 | подписи и вторичные данные |
| selection-cyan | #E6F0FF | выбранные строки/узлы |
| danger-beak | #E62E2D | ошибки и опасные действия |
| danger-pulse | #FF4D4F | активный критический alert |
| danger-soft | #FFF1F0 | предупреждающая поверхность |
| focus-ring | #0052CC | видимый клавиатурный focus |

## 3. Типографика и иконки

- UI: Segoe UI Variable на Windows; Inter как переносимая альтернатива.
- Технические ID, версии, hash и адреса: JetBrains Mono или системный моноширинный fallback.
- SVG grid: 24×24, базовая толщина 1.75 px.
- Иконка имеет синий/тёмный контур и один смысловой красный акцент.
- Не использовать цвет как единственное кодирование статуса: текст, форма или пиктограмма обязательны.

## 4. Сетка и геометрия

- Базовый шаг: 8 logical px.
- Минимальный размер окна: 1100×720 logical px.
- Верхний header: около 56–64 px.
- Sidebar: около 220 px.
- Inspector drawer: около 360 px.
- Радиус карточек: 12 px.
- Радиус интерактивных control: 6–8 px.
- Векторное масштабирование для HiDPI и 4K.

Размеры — исходные ориентиры; responsive режим адаптируется к меньшему размеру, а не обрезает контент.

## 5. Элементы

- Primary action: синий фон, белый текст.
- Secondary action: белый фон, синяя рамка и текст.
- Destructive action: белый фон, красная рамка; красная заливка — только при явном подтверждении/наведении.
- Status pill: OK, WARNING, ERROR, UNKNOWN и UNSUPPORTED имеют разные подписи и визуальные формы.
- Driver badge: SIGNED/VERIFIED, INVALID, UNKNOWN и UNSIGNED не объединяются в один статус.
- Таблицы: сортировка, поиск, фильтрация, закреплённый заголовок и видимый фокус.
- Inspector Drawer: паспорт узла, идентификаторы, драйвер, доказательства, события и доступные операции.

## 6. Duck Agent states

- Surface: спокойная утка, состояние соответствует фактическим данным.
- Scanning: ограниченная анимация сканирования.
- Finding: подсветка узла только после получения диагностики.
- Critical: красный alert с сообщением и временем события.
- Kernel Dive: экспертные представления доступны только при наличии данных провайдера.

Движение не должно изображать DPC/ISR без настоящего источника. Предусмотреть reduced-motion.

## 7. Доступность

- Клавиатурная навигация и логичный порядок Tab.
- Видимый focus ring толщиной около 2 px.
- Контраст текста минимум WCAG AA для обычного текста.
- Масштабирование UI и длинных идентификаторов.
- Локализация без захардкоженной ширины текста.
- Screen-reader labels на кнопках и интерактивных графах.
- Описание конфликтов словами, не только цветом.

## 8. Текущая реализация

Первый Slint экран использует базовую палитру, sidebar, dashboard, карточки, read-only summary и сканирование. Полный набор 180 SVG-иконок, анимация маскота, граф топологии, Inspector Drawer, tray и HiDPI QA остаются задачами roadmap.


## 9. Retro-Future Luxury shell layer

The shared [Retro-Future Luxury UI Standard v1](RETRO_FUTURE_LUXURY_UI_STANDARD_V1.md) is applied as a material/interaction layer over Tri-Color Duck UI. The OPlague identity remains read-only, with cyan structural/measurement cues, amber attention, red critical states and neutral graphite/porcelain surfaces.

The native Slint application compiles from `apps/desktop/ui/app.slint` (see `apps/desktop/build.rs`). The desktop receives a 68 px title/status band, graphite metal surfaces, slightly rounded active navigation, a 44 px action baseline and a restrained warm-metal primary action. The Tk utility theme exposes separate `MATERIAL_TOKENS`; the one-palette `PALETTES["dak"]` semantic contract is deliberately unchanged.

Symbian/Pocket PC interaction influence is limited to predictable option hierarchy, direct navigation and explicit command surfaces. Primary actions remain keyboard-focusable and labelled. XP-like depth is reserved for title chrome and pressed/active controls. Workbench data panes remain opaque.

Read-only scope, package provenance, driver signatures, compatibility evidence and telemetry truth are unchanged. Material styling never implies that a driver operation or hardware scan occurred.
