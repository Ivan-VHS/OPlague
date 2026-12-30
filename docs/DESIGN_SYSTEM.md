# OPlague · MORA Device Workbench 2026

## Product boundary

OPlague is a local, read-only device inventory and evidence workbench. MORA changes presentation, not the hardware contract: scan, inspect and export evidence remain the supported operations. Driver, firmware, device configuration, kernel and ring-0 mutations remain unavailable unless separately specified and authorized by the product's security architecture.

## Screens

- **Overview & Pulse:** actual inventory counts, scan status, evidence completeness and warnings. Unknown values stay unknown; no synthetic hardware metrics.
- **Bus Topology:** PCI/PCIe/USB graph and node selection, with a stable details inspector.
- **UDRV Unifier / Package Forge:** explicit source selection, manifest review, build and integrity verification for data-only bundles.
- **Driver Evidence:** signed/verified/invalid/unknown states, source references, timestamps and checksums.
- **Latency Lab:** only real provider data; unsupported ETW measurements remain N/A.
- **Settings:** MORA Dark/Light, reduced motion, text scale and accessibility.

## Visual system

Smoked charcoal and walnut surfaces; brushed blue-silver for primary inspection actions; coral danger; warm porcelain for the light theme. The same 8 px grid, 44 px targets, 2 px focus and tactile hover/pressed states apply. The native Slint workbench remains responsive from a 900 logical-pixel window width; on compact windows, the inspector and secondary panels are expected to move to stacked layouts rather than hide data.

## Native architecture

The Slint tree is the native view layer. Rust application services and `oplague-core` own device inventory, hardware adapter and evidence state. UI callbacks request only the declared read-only scan/export and safe bundle operations; they do not call arbitrary shell commands or privileged hardware interfaces.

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
