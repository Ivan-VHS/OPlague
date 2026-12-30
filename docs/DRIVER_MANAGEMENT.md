# Driver and device inspection boundary

## 0. Режимы: инспекция и применение

Инспекция, разбор INF/ZIP, построение совместимости и создание плана по умолчанию остаются read-only. Это не означает, что OPlague является только просмотрщиком: для Windows добавлен отдельный исполнитель `tools.driver_apply`, который применяет только операции `install` и `update` через фиксированный `%WINDIR%/System32/pnputil.exe`.

Применение возможно лишь при одновременном выполнении условий: пакет повторно хешируется и совпадает с планом; SHA-256 выбранного INF совпадает с digest, включённым в план при его создании; INF находится внутри выбранного каталога распакованного пакета без символьных ссылок; INF повторно разбирается, и сам файл содержит тот же Hardware ID, который указан в плане; целевое устройство повторно обнаружено через локальный PnP inventory, и живой Hardware ID по-прежнему совпадает с ID из плана; аудит пакета имеет состояние `passed`; подпись обозначена в evidence как `trusted` (окончательную проверку подписи и политики выполняет Windows при установке); отсутствуют блокеры и предупреждения; процесс запущен с правами администратора; оператор передал точную строку `INSTALL DRIVER <plan_sha256>` либо `UPDATE DRIVER <plan_sha256>`.

План без привязанного INF digest остаётся валидным read-only планом, но не получает apply capability. `pnputil` вызывается аргументами без shell. Операции firmware, произвольный EXE/installer payload, загрузка DLL, обход политики подписи, удаление/отключение устройств и rollback без закреплённого исходного пакета не реализованы. Подтверждение в CLI — явное подтверждение оператора, но не криптографическая личность; конечную политику установки и подписи контролирует Windows.


## 1. Каталог пакетов

## 1. Supported inspection

- Collect present Plug-and-Play identity, hardware/compatible IDs, state and available driver metadata through read-only providers.
- Inspect bounded INF, ZIP and UDRV inputs without executing package payloads or evaluating INF directives.
- Record SHA-256 values, package provenance, archive limits and Authenticode signer/signature metadata.
- Compare normalized hardware identifiers and rank candidate packages for human review.
- Generate a descriptive, immutable review plan with evidence, warnings, blockers and freshness checks.

An exact hardware-ID match is candidate evidence, not compatibility certification. A valid signature is publisher metadata, not a safety verdict.

## 2. Prohibited system effects

OPlague never stages, installs, updates, removes, enables, disables, restarts, unloads or rolls back devices or drivers. It does not invoke PnPUtil, start a privileged broker, elevate itself, request administrator privileges, execute installers, load inspected DLLs, flash firmware or issue arbitrary device IOCTLs.

The UI and CLI expose no command that performs those operations. There is no supported driver/device mutation backend in this product.

## 3. Review-plan semantics

A driver-operation plan is a non-executable review document. Its digest detects accidental or deliberate content changes; it is not an authorization token and does not grant execution capability. Every described step is marked non-mutating. execution_supported is always false.

Freshness checking can report whether the selected package and device evidence still match the plan. A fresh plan remains a report and cannot be applied by OPlague.

## 4. Recovery and operator responsibility

OPlague does not attempt rollback because it does not modify host state. Users who need to change Windows drivers must use the appropriate Windows administration workflow independently of OPlague. OPlague's evidence reports can support that decision but do not perform it.

## 5. Lifecycle states

Discovered → Inspected → EvidenceValidated → CompatibilityReviewed → PlanPrepared → Reviewed.

Failure paths include Rejected, Blocked, StaleEvidence and ManualReviewRequired. There is no Applying, Verifying, Completed or RolledBack execution state in OPlague.

## 6. Explicit non-goals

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
