# Driver Vault, Clean-Extract и жизненный цикл драйвера

## 0. Режимы: инспекция и применение

Инспекция, разбор INF/ZIP, построение совместимости и создание плана по умолчанию остаются read-only. Это не означает, что OPlague является только просмотрщиком: для Windows добавлен отдельный исполнитель `tools.driver_apply`, который применяет только операции `install` и `update` через фиксированный `%WINDIR%/System32/pnputil.exe`.

Применение возможно лишь при одновременном выполнении условий: пакет повторно хешируется и совпадает с планом; SHA-256 выбранного INF совпадает с digest, включённым в план при его создании; INF находится внутри выбранного каталога распакованного пакета без символьных ссылок; INF повторно разбирается, и сам файл содержит тот же Hardware ID, который указан в плане; целевое устройство повторно обнаружено через локальный PnP inventory, и живой Hardware ID по-прежнему совпадает с ID из плана; аудит пакета имеет состояние `passed`; подпись обозначена в evidence как `trusted` (окончательную проверку подписи и политики выполняет Windows при установке); отсутствуют блокеры и предупреждения; процесс запущен с правами администратора; оператор передал точную строку `INSTALL DRIVER <plan_sha256>` либо `UPDATE DRIVER <plan_sha256>`.

План без привязанного INF digest остаётся валидным read-only планом, но не получает apply capability. `pnputil` вызывается аргументами без shell. Операции firmware, произвольный EXE/installer payload, загрузка DLL, обход политики подписи, удаление/отключение устройств и rollback без закреплённого исходного пакета не реализованы. Подтверждение в CLI — явное подтверждение оператора, но не криптографическая личность; конечную политику установки и подписи контролирует Windows.


## 1. Каталог пакетов

Driver Vault хранит неизменённый оригинальный пакет и отдельную запись происхождения: источник, URL/путь импорта, дата получения, SHA-256, поставщик, версия, класс, Hardware IDs, Compatible IDs, целевые ОС, зависимости и состояние подписи.

Имя файла не является доказательством поставщика или версии. Источником версии являются метаданные пакета и/или доверенный API ОС; противоречия фиксируются.

## 2. Clean-Extract pipeline

1. Создать временный каталог с ограниченными правами.
2. Проверить тип, размер, число файлов и вложенность архивов.
3. Распаковать только поддерживаемые форматы без запуска скриптов/installer payload.
4. Разобрать INF как декларативный текст с ограничениями парсера.
5. Найти ссылки на SYS/CAT/DLL и установить их принадлежность.
6. Построить dependency manifest.
7. Проверить hash и подписи оригинальных артефактов.
8. Сформировать отчёт с состояниями «обнаружено / неизвестно / подтверждено».
9. Сохранить оригинал неизменным.
10. Подготовить новый пакет только как отдельный артефакт.

EXE — исполняемый файл. По умолчанию он не запускается. Если поддерживается документированный vendor extraction switch, он применяется только в изолированной среде и с видимым согласием пользователя. Иначе пакет помечается «требуется внешний безопасный источник/ручная распаковка».

## 3. Цифровые подписи

- Проверять подпись средствами доверенной ОС/каталога сертификатов.
- Записывать сертификат подписанта, цепочку, timestamp и результат проверки.
- Проверять, что CAT покрывает файлы пакета.
- Любое изменение подписанного пакета аннулирует исходное доказательство целостности.
- Локальный self-signed certificate не приравнивается к Microsoft WHQL или доверенной подписи производителя.
- Не отключать enforcement ради установки неподписанного пакета.

## 4. Совместимость

Совместимость оценивается по ОС/build/архитектуре, Hardware ID/Compatible ID, классу, зависимостям, подписи и известным ограничениям. Статус кандидата: Compatible, PotentiallyCompatible, Conflict, Unsupported или Unknown. Unknown не превращается в Compatible.

## 5. Установка и удаление

Любая write операция обязана иметь:
- точное устройство и пакет;
- diff ожидаемых изменений;
- проверку платформы и подписи;
- проверку зависимостей;
- проверенный baseline/snapshot;
- подтверждение пользователя;
- запуск через allowlisted OS API/service;
- post-install validation;
- журнал результата;
- план отката.

Операции запрещаются, если не удаётся получить необходимый snapshot, проверить целевой пакет или установить безопасное состояние для восстановления.

В Windows механизм должен опираться на SetupAPI/Configuration Manager и документированные операции Driver Store. Нельзя самостоятельно удалять случайные файлы из DriverStore или чистить нераспознанные registry keys.

## 6. Сиротские устройства и пакеты

Понятия «дублирующийся», «старый» и «неиспользуемый» требуют доказательства. Не удалять устройства из-за совпадения friendly name. Сравнивать instance IDs, parent/child relationship, hardware IDs, provider и package bindings. Сначала показывать preview и предлагать экспорт/backup.

## 7. Driver Lifecycle состояния

Discovered → CandidateFound → PackageVerified → CompatibilityChecked → PlanPrepared → SnapshotVerified → AwaitingConfirmation → Applying → Verifying → Completed.

При отказе: Rejected, Failed, RollbackRequired, RolledBack или ManualRecoveryRequired. Все переходы сопровождаются структурированным событием.


## 8. Supported Windows operation path

The Python workbench now exposes a managed Windows operation executor in `oplague/driver_operations.py` and the `driver` CLI group.

| Operation | Entry point | Required checks |
|---|---|---|
| Install/update INF | `driver apply` | package tree digest, INF/catalogue signature, exact live Hardware ID, single affected-device scope, administrator token, exported previous package when updating |
| Enable/disable device | `driver device enable|disable` | exact instance ID, administrator token, explicit confirmation |
| Restart device | `driver device restart` | exact instance ID, administrator token, explicit confirmation |
| Remove device instance | `driver device remove` | exact instance ID, administrator token, explicit confirmation |
| Recovery | automatic on failed post-install verification | exported prior INF is reapplied; outcome is journaled as rolled back or recovery required |

The confirmation phrase is `APPLY OPLAGUE DRIVER CHANGE`. Commands use an argument vector with `shell=False`; the executor never passes `/force` or a wildcard to PnPUtil. Driver updates fail closed when the existing package cannot be exported. Package installation is scoped to a single enumerated device because PnPUtil's `/install` applies to matching devices rather than accepting a single instance ID.

The local JSONL journal is stored under the user's local OPlague application directory unless an explicit journal path is injected by a test or host integration. The journal contains transaction identity, time, target, state, outcome and recovery path. The exported prior package is retained for operator-controlled recovery.

The Windows backend uses the documented PnPUtil `/add-driver`, `/export-driver`, `/enable-device`, `/disable-device`, `/restart-device` and `/remove-device` commands. Other platforms currently provide evidence and analysis only; no Windows behavior is silently emulated elsewhere.

## 9. Verification and qualification

- Cross-platform fake-backend tests cover confirmation, elevation, package tampering, plan tampering, target matching, successful commit and rollback after failed verification.
- The normal Python suite covers the existing parser, report and registry behavior.
- Windows VM qualification must exercise signed packages, update from a known previous package, failed post-install verification, offline device removal, recovery after reboot and interrupted transactions.
- A successful PnPUtil exit code is not sufficient: the operation commits only after the requested device state is observed.
