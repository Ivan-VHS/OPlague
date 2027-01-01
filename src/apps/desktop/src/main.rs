mod theme_mode;
mod localization;
mod language_mode;

slint::include_modules!();

use oplague_core::{BusType, DeviceStatus, InventorySnapshot, SignatureState};
use oplague_manager::DashboardStatus;
use slint::ComponentHandle;
use std::cell::RefCell;
use std::rc::Rc;
use std::fs::OpenOptions;
use std::io::Write;
use std::time::{SystemTime, UNIX_EPOCH};

fn bus_label(bus: BusType) -> &'static str {
    match bus {
        BusType::Pci => "PCI / PCIe",
        BusType::Usb => "USB",
        BusType::Hid => "HID",
        BusType::Acpi => "ACPI",
        BusType::Audio => "Audio",
        BusType::Network => "Network",
        BusType::Unknown => "Unknown bus",
    }
}

fn device_status_label(status: DeviceStatus) -> &'static str {
    match status {
        DeviceStatus::Present => "Present",
        DeviceStatus::Problem => "Problem",
        DeviceStatus::Unknown => "Unknown",
    }
}

fn signature_label(signature: SignatureState) -> &'static str {
    match signature {
        SignatureState::Verified => "Verified",
        SignatureState::Invalid => "Invalid",
        SignatureState::Unknown => "Unknown",
    }
}

fn topology_text(snapshot: &InventorySnapshot) -> String {
    let buses = [
        BusType::Pci, BusType::Usb, BusType::Hid, BusType::Acpi,
        BusType::Audio, BusType::Network, BusType::Unknown,
    ];
    let bus_lines = buses.iter().map(|bus| {
        let count = snapshot.devices.iter().filter(|device| device.bus == *bus).count();
        format!("{}: {}", bus_label(*bus), count)
    }).collect::<Vec<_>>().join("\n");
    let present = snapshot.devices.iter()
        .filter(|device| device.status == DeviceStatus::Present).count();
    let problem = snapshot.devices.iter()
        .filter(|device| device.status == DeviceStatus::Problem).count();
    let unknown = snapshot.devices.iter()
        .filter(|device| device.status == DeviceStatus::Unknown).count();

    format!(
        "TOPOLOGY · LAST SNAPSHOT\nPlatform: {}\nProvider supported: {}\nCoverage complete: {}\n\n{}\n\nDevice state: present={} · problem={} · unknown={}",
        snapshot.platform, snapshot.supported, snapshot.coverage_complete,
        bus_lines, present, problem, unknown
    )
}

fn inventory_text(snapshot: &InventorySnapshot) -> (String, String) {
    if !snapshot.supported {
        let detail = snapshot
            .warnings
            .first()
            .cloned()
            .unwrap_or_else(|| "Системный адаптер этой платформы ещё не подключён.".to_owned());
        return ("Адаптер недоступен".to_owned(), detail);
    }

    if snapshot.devices.is_empty() {
        return (
            "Устройства не обнаружены".to_owned(),
            "Сканирование завершено; проверьте доступность системного инвентаризатора.".to_owned(),
        );
    }

    let names = snapshot
        .devices
        .iter()
        .take(12)
        .map(|device| {
            let hardware_ids = if device.hardware_ids.is_empty() {
                "hardware IDs: not reported".to_owned()
            } else {
                format!(
                    "hardware IDs: {}",
                    device.hardware_ids.iter().take(4).cloned().collect::<Vec<_>>().join(", ")
                )
            };
            let driver = match &device.driver {
                Some(binding) => format!(
                    "driver: {} · version: {} · signature: {}",
                    binding.name,
                    binding.version.as_deref().unwrap_or("not reported"),
                    signature_label(binding.signature),
                ),
                None => "driver: not reported".to_owned(),
            };
            format!(
                "• {}\n  bus: {} · state: {}\n  {}\n  {}",
                device.friendly_name,
                bus_label(device.bus),
                device_status_label(device.status),
                hardware_ids,
                driver,
            )
        })
        .collect::<Vec<_>>()
        .join("\n\n");
    let overflow = snapshot.devices.len().saturating_sub(12);
    let summary = if overflow > 0 {
        format!(
            "{} устройств обнаружено (+ ещё {})",
            snapshot.devices.len(),
            overflow
        )
    } else {
        format!("{} устройств обнаружено", snapshot.devices.len())
    };
    let detail = format!(
        "{}\n\nТолько чтение: конфигурация и драйверы не изменялись.",
        names
    );
    (summary, detail)
}

fn warnings_text(snapshot: &InventorySnapshot) -> String {
    if snapshot.warnings.is_empty() {
        return "Предупреждения поставщика не зарегистрированы.".to_owned();
    }

    snapshot
        .warnings
        .iter()
        .enumerate()
        .map(|(index, warning)| format!("{}. {}", index + 1, warning))
        .collect::<Vec<_>>()
        .join("\n")
}

fn apply_snapshot(window: &MainWindow, snapshot: &InventorySnapshot) {
    let (summary, detail) = inventory_text(snapshot);
    let pci_count = snapshot
        .devices
        .iter()
        .filter(|device| device.bus == BusType::Pci)
        .count();
    let usb_count = snapshot
        .devices
        .iter()
        .filter(|device| device.bus == BusType::Usb)
        .count();

    window.set_device_count(snapshot.devices.len().to_string().into());
    window.set_pci_count(pci_count.to_string().into());
    window.set_usb_count(usb_count.to_string().into());
    window.set_devices_summary(summary.into());
    window.set_device_list(detail.into());
    window.set_warnings_text(warnings_text(snapshot).into());

    let provider_state = if snapshot.supported {
        "provider available"
    } else {
        "provider unavailable"
    };
    let dashboard = DashboardStatus::local_defaults();
    window.set_status_text(
        format!(
            "{} · {} · coverage complete: {}\n{}",
            snapshot.platform,
            provider_state,
            snapshot.coverage_complete,
            dashboard.summary()
        )
        .into(),
    );
}

fn export_snapshot() -> Result<String, String> {
    let snapshot = oplague_hardware::discover();
    let (summary, _details) = inventory_text(&snapshot);
    let pci_count = snapshot
        .devices
        .iter()
        .filter(|device| device.bus == BusType::Pci)
        .count();
    let usb_count = snapshot
        .devices
        .iter()
        .filter(|device| device.bus == BusType::Usb)
        .count();
    let payload = format!(
        "OPlague hardware snapshot\nPlatform: {}\nProvider supported: {}\nCoverage complete: {}\nDevices: {}\nPCI: {}\nUSB: {}\n\n{}\n\nWarnings:\n{}\n",
        snapshot.platform,
        snapshot.supported,
        snapshot.coverage_complete,
        snapshot.devices.len(),
        pci_count,
        usb_count,
        summary,
        warnings_text(&snapshot)
    );

    let timestamp = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis();
    for attempt in 0..8_u8 {
        let path = std::env::temp_dir().join(format!("oplague-inventory-{timestamp}-{attempt}.txt"));
        match OpenOptions::new().write(true).create_new(true).open(&path) {
            Ok(mut file) => {
                if let Err(error) = file.write_all(payload.as_bytes()) {
                    drop(file);
                    let _ = std::fs::remove_file(&path);
                    return Err(error.to_string());
                }
                return Ok(path.display().to_string());
            }
            Err(error) if error.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(error) => return Err(error.to_string()),
        }
    }

    Err("Не удалось создать уникальный файл снимка.".to_owned())
}

#[cfg(test)]
mod tests {
    use super::*;
    use oplague_core::{DriverBinding, HardwareDevice};

    fn sample_snapshot() -> InventorySnapshot {
        InventorySnapshot {
            platform: "Linux".to_owned(),
            supported: true,
            coverage_complete: true,
            devices: vec![HardwareDevice {
                instance_id: "PCI\\\\VEN_1234&DEV_5678".to_owned(),
                friendly_name: "Example PCI device".to_owned(),
                bus: BusType::Pci,
                hardware_ids: vec!["PCI\\\\VEN_1234&DEV_5678".to_owned()],
                driver: Some(DriverBinding {
                    name: "example-driver".to_owned(),
                    version: Some("1.2.3".to_owned()),
                    signature: SignatureState::Verified,
                }),
                status: DeviceStatus::Present,
            }],
            warnings: Vec::new(),
        }
    }

    #[test]
    fn inventory_view_exposes_real_hardware_and_driver_evidence() {
        let (_, detail) = inventory_text(&sample_snapshot());
        assert!(detail.contains("Example PCI device"));
        assert!(detail.contains("PCI / PCIe"));
        assert!(detail.contains("PCI\\\\VEN_1234&DEV_5678"));
        assert!(detail.contains("example-driver"));
        assert!(detail.contains("1.2.3"));
        assert!(detail.contains("Verified"));
        assert!(detail.contains("Present"));
    }

    #[test]
    fn topology_view_reports_each_bus_and_observed_device_state() {
        let snapshot = sample_snapshot();
        let topology = topology_text(&snapshot);
        assert!(topology.contains("PCI / PCIe: 1"));
        assert!(topology.contains("USB: 0"));
        assert!(topology.contains("present=1"));
        assert!(topology.contains("problem=0"));
        assert!(topology.contains("unknown=0"));
    }

    #[test]
    fn unsupported_provider_never_claims_empty_inventory_is_healthy() {
        let snapshot = InventorySnapshot::empty("UnsupportedOS", false);
        let (summary, detail) = inventory_text(&snapshot);
        assert_eq!(summary, "Адаптер недоступен");
        assert!(detail.contains("адаптер"));
        assert!(topology_text(&snapshot).contains("Provider supported: false"));
    }
}


fn tr(locale: &str, key: &str, fallback: &str) -> slint::SharedString {
    localization::translate(locale, key, fallback).into()
}

fn apply_locale(window: &MainWindow, locale: &str) {
    window.set_header_local(tr(locale, "oplague.header.local", "LOCAL · INVENTORY"));
    window.set_header_inspection(tr(locale, "oplague.header.inspection", "INSPECTION"));
    window.set_header_export(tr(locale, "oplague.header.export", "Export"));
    window.set_nav_file(tr(locale, "oplague.nav.file", "File"));
    window.set_nav_overview(tr(locale, "oplague.nav.overview", "Overview"));
    window.set_nav_topology(tr(locale, "oplague.nav.topology", "Topology"));
    window.set_nav_execution(tr(locale, "oplague.nav.execution", "Execution"));
    window.set_nav_diagnostics(tr(locale, "oplague.nav.diagnostics", "Diagnostics"));
    window.set_nav_devices(tr(locale, "oplague.nav.devices", "Devices"));
    window.set_nav_profiles(tr(locale, "oplague.nav.profiles", "Profiles"));
    window.set_nav_settings(tr(locale, "oplague.nav.settings", "Settings"));
    window.set_nav_system(tr(locale, "oplague.nav.system", "System"));
    window.set_nav_change_plans(tr(locale, "oplague.nav.changePlans", "CHANGE PLANS · APPROVAL REQUIRED"));
    window.set_nav_workspace(tr(locale, "oplague.nav.workspace", "WORKSPACE"));
    window.set_nav_evidence_first(tr(locale, "oplague.nav.evidenceFirst", "EVIDENCE-FIRST WORKBENCH"));
    window.set_card_inspection_only(tr(locale, "oplague.card.inspectionOnly", "INSPECTION ONLY · EVIDENCE BEFORE ACTION"));
    window.set_card_static_workflow(tr(locale, "oplague.card.staticWorkflow", "STATIC WORKFLOW MAP · NOT LIVE PROGRESS"));
    window.set_card_broker_missing(tr(locale, "oplague.card.brokerMissing", "No qualified change broker is connected."));
    window.set_card_privileged_notice(tr(locale, "oplague.card.privilegedNotice", "Privileged driver/device changes require a separately qualified broker."));
    window.set_health_title(tr(locale, "oplague.health.title", "HEALTH RADAR"));
    window.set_health_not_calculated(tr(locale, "oplague.health.notCalculated", "Health index has not been calculated"));
    window.set_health_awaiting_evidence(tr(locale, "oplague.health.awaitingEvidence", "The assessment will appear only after a complete set of verifiable data is available."));
    window.set_equipment_title(tr(locale, "oplague.equipment.title", "EQUIPMENT"));
    window.set_equipment_subtitle(tr(locale, "oplague.equipment.subtitle", "PCI · USB · local inventory"));
    window.set_inventory_title(tr(locale, "oplague.inventory.title", "LOCAL INVENTORY"));
    window.set_inventory_description(tr(locale, "oplague.inventory.description", "Safe mode: the application only reads hardware information. Driver installation, removal and reconfiguration are not performed."));
    window.set_safe_settings_title(tr(locale, "oplague.safe.title", "SAFE-MODE SETTINGS"));
    window.set_safe_settings_subtitle(tr(locale, "oplague.safe.subtitle", "Local inventory · read only"));
    window.set_safe_settings_description(tr(locale, "oplague.safe.description", "Driver changes, package installation and device reconfiguration are unavailable in this build. The interface does not simulate operations without a verified adapter."));
    window.set_action_rescan(tr(locale, "oplague.action.rescan", "Rescan inventory"));
    window.set_stage_bus_topology(tr(locale, "oplague.stage.busTopology", "BUS TOPOLOGY EVIDENCE"));
    window.set_stage_pci(tr(locale, "oplague.stage.pci", "PCI devices"));
    window.set_stage_usb(tr(locale, "oplague.stage.usb", "USB devices"));
    window.set_stage_all_devices(tr(locale, "oplague.stage.allDevices", "All enumerated devices"));
    window.set_action_refresh_topology(tr(locale, "oplague.action.refreshTopology", "Refresh topology"));
    window.set_stage_device_registry(tr(locale, "oplague.stage.deviceRegistry", "DEVICE REGISTRY · READ ONLY"));
    window.set_action_refresh_registry(tr(locale, "oplague.action.refreshRegistry", "Refresh device registry"));
    window.set_stage_driver_evidence(tr(locale, "oplague.stage.driverEvidence", "DRIVER PACKAGE EVIDENCE"));
    window.set_stage_driver_subtitle(tr(locale, "oplague.stage.driverSubtitle", "Package inventory and compatibility evidence"));
    window.set_action_inspect_packages(tr(locale, "oplague.action.inspectPackages", "Inspect package evidence"));
    window.set_stage_latency(tr(locale, "oplague.stage.latency", "LATENCY EVIDENCE"));
    window.set_stage_latency_subtitle(tr(locale, "oplague.stage.latencySubtitle", "ETW / DPC / ISR"));
    window.set_action_check_provider(tr(locale, "oplague.action.checkProvider", "Check provider"));
    window.set_stage_snapshot(tr(locale, "oplague.stage.snapshot", "SNAPSHOT & RECOVERY EVIDENCE"));
    window.set_action_export_snapshot(tr(locale, "oplague.action.exportSnapshot", "Export local snapshot"));
    window.set_action_snapshot_history(tr(locale, "oplague.action.snapshotHistory", "Check snapshot history"));
    window.set_stage_warnings(tr(locale, "oplague.stage.warnings", "PROVIDER & INVENTORY WARNINGS"));
    window.set_action_refresh_warnings(tr(locale, "oplague.action.refreshWarnings", "Refresh warnings"));
    window.set_stage_activity(tr(locale, "oplague.stage.activity", "LOCAL ACTIVITY RECEIPTS"));
    window.set_activity_no_writes(tr(locale, "oplague.activity.noWrites", "Installation, removal and system reconfiguration operations are not performed."));
    window.set_adapter_unavailable(tr(locale, "oplague.adapter.unavailable", "ADAPTER NOT CONNECTED"));
    window.set_adapter_unavailable_description(tr(locale, "oplague.adapter.unavailableDescription", "This section has no active system provider in the current Rust/Slint application. The interface does not substitute demo data for missing operations."));
    window.set_unavailable_actions(tr(locale, "oplague.adapter.unavailableActions", "Unavailable actions remain disabled. Driver installation, removal and changes are not performed."));
    window.set_inspector_title(tr(locale, "oplague.inspector.title", "INSPECTOR"));
    window.set_inspector_equipment(tr(locale, "oplague.inspector.equipment", "EQUIPMENT"));
    window.set_inspector_pci(tr(locale, "oplague.inspector.pci", "PCI / PCIe"));
    window.set_inspector_usb(tr(locale, "oplague.inspector.usb", "USB"));
    window.set_inspector_last_scan(tr(locale, "oplague.inspector.lastScan", "LAST SCAN"));
    window.set_inspector_devices(tr(locale, "oplague.inspector.deviceList", "DEVICE LIST"));
    window.set_inspector_adapter(tr(locale, "oplague.inspector.adapterState", "ADAPTER STATE"));
    window.set_inspector_warnings(tr(locale, "oplague.inspector.warnings", "WARNINGS"));
    window.set_inspector_scan(tr(locale, "oplague.inspector.scan", "Scan"));
    window.set_inspector_export(tr(locale, "oplague.inspector.export", "Export snapshot"));
    window.set_footer_read_only(tr(locale, "oplague.footer.readOnly", "LOCAL · READ ONLY · NO DRIVER WRITES"));
    window.set_footer_product(tr(locale, "oplague.footer.product", "DAK · OPlague · READ ONLY"));
    window.set_language_index(localization::supported_languages().iter().position(|(tag, _)| tag == locale).unwrap_or(0) as i32);
}


fn format_localized(locale: &str, key: &str, fallback: &str, values: &[(&str, String)]) -> slint::SharedString {
    let mut text = localization::translate(locale, key, fallback);
    for (name, value) in values {
        text = text.replace(&format!("{{{name}}}"), value);
    }
    text.into()
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let window = MainWindow::new()?;
    let available = localization::supported_languages();
    let locale_names = available.iter().map(|(_, name)| slint::SharedString::from(name.as_str())).collect::<Vec<_>>();
    window.set_language_options(slint::ModelRc::new(slint::VecModel::from(locale_names)));
    let preferred_locale = language_mode::load().unwrap_or_else(localization::system_tag);
    let initial_locale = localization::normalize_tag(&preferred_locale);
    apply_locale(&window, &initial_locale);

    let selected_locale = Rc::new(RefCell::new(initial_locale.clone()));
    let locale_window = window.as_weak();
    let locale_for_callback = Rc::clone(&selected_locale);
    window.on_language_selected(move |display_name| {
        if let Some(tag) = localization::tag_for_display_name(display_name.as_str()) {
            if let Err(error) = language_mode::save(&tag) {
                if let Some(window) = locale_window.upgrade() {
                    window.set_status_text(
                        localization::translate(&tag, "oplague.status.localeSaveError", "Could not save language preference.")
                            .replace("{error}", &error.to_string()).into()
                    );
                }
            }
            *locale_for_callback.borrow_mut() = tag.clone();
            if let Some(window) = locale_window.upgrade() {
                apply_locale(&window, &tag);
            }
        }
    });



    let initial_theme = theme_mode::load();
    window.set_dark_mode(initial_theme.is_dark());

    let theme_window = window.as_weak();
    let theme_locale = Rc::clone(&selected_locale);
    window.on_theme_mode_changed(move |dark| {
        let mode = if dark { theme_mode::ThemeMode::Dark } else { theme_mode::ThemeMode::Light };
        if let Err(error) = theme_mode::save(mode) {
            if let Some(window) = theme_window.upgrade() {
                let locale = theme_locale.borrow().clone();
                window.set_status_text(format_localized(
                    &locale,
                    "oplague.status.themeSaveError",
                    "Theme changed for this session but could not be saved: {error}",
                    &[("error", error.to_string())],
                ));
            }
        }
    });
    let initial = oplague_hardware::discover();
    let latest_snapshot = Rc::new(RefCell::new(initial.clone()));
    apply_snapshot(&window, &initial);

    let scan_window = window.as_weak();
    let scan_snapshot = Rc::clone(&latest_snapshot);
    window.on_scan_requested(move || {
        let snapshot = oplague_hardware::discover();
        *scan_snapshot.borrow_mut() = snapshot.clone();
        if let Some(window) = scan_window.upgrade() {
            apply_snapshot(&window, &snapshot);
        }
    });

    let export_window = window.as_weak();
    let export_locale = Rc::clone(&selected_locale);
    window.on_export_requested(move || {
        let locale = export_locale.borrow().clone();
        let message = match export_snapshot() {
            Ok(path) => format_localized(&locale, "oplague.status.snapshotSaved", "Snapshot saved: {path}", &[("path", path)]),
            Err(error) => format_localized(&locale, "oplague.status.snapshotExportFailed", "Snapshot export failed: {error}", &[("error", error.to_string())]),
        };
        if let Some(window) = export_window.upgrade() {
            window.set_status_text(message);
        }
    });

    let overview_window = window.as_weak();
    let overview_snapshot = Rc::clone(&latest_snapshot);
    window.on_overview_requested(move || {
        let snapshot = oplague_hardware::discover();
        *overview_snapshot.borrow_mut() = snapshot.clone();
        if let Some(window) = overview_window.upgrade() {
            apply_snapshot(&window, &snapshot);
        }
    });

    let topology_window = window.as_weak();
    let topology_snapshot = Rc::clone(&latest_snapshot);
    window.on_topology_requested(move || {
        if let Some(window) = topology_window.upgrade() {
            window.set_status_text(topology_text(&topology_snapshot.borrow()).into());
        }
    });

    let udb_window = window.as_weak();
    let udb_locale = Rc::clone(&selected_locale);
    let udb_snapshot = Rc::clone(&latest_snapshot);
    window.on_udb_requested(move || {
        if let Some(window) = udb_window.upgrade() {
            let snapshot = udb_snapshot.borrow();
            let (_, details) = inventory_text(&snapshot);
            let heading = format!(
                "UNIFIED DEVICE BUS · READ-ONLY\n{} devices · provider supported={} · coverage complete={}\n\n{}",
                snapshot.devices.len(), snapshot.supported, snapshot.coverage_complete, details
            );
            window.set_device_list(heading.into());
            let locale = udb_locale.borrow().clone();
            window.set_status_text(localization::translate(
                &locale,
                "oplague.status.udbLoaded",
                "UDB detail view loaded from the last normalized hardware snapshot. No device changes were requested."
            ).into());
        }
    });

    let packages_window = window.as_weak();
    let packages_locale = Rc::clone(&selected_locale);
    window.on_packages_requested(move || {
        if let Some(window) = packages_window.upgrade() {
            let locale = packages_locale.borrow().clone();
            window.set_status_text(localization::translate(
                &locale,
                "oplague.status.packagesUnavailable",
                "Packages and updates · package inspection and installation APIs are not connected. No system changes were performed."
            ).into());
        }
    });

    let latency_window = window.as_weak();
    let latency_locale = Rc::clone(&selected_locale);
    window.on_latency_requested(move || {
        if let Some(window) = latency_window.upgrade() {
            let locale = latency_locale.borrow().clone();
            window.set_status_text(localization::translate(
                &locale,
                "oplague.status.latencyUnavailable",
                "Latency lab · ETW/DPC/ISR provider is not connected; values are not fabricated."
            ).into());
        }
    });

    let snapshots_window = window.as_weak();
    let snapshots_locale = Rc::clone(&selected_locale);
    window.on_snapshots_requested(move || {
        if let Some(window) = snapshots_window.upgrade() {
            let locale = snapshots_locale.borrow().clone();
            window.set_status_text(localization::translate(
                &locale,
                "oplague.status.snapshotsUnavailable",
                "Snapshot & Recovery · saved snapshot history is not connected yet. Use Export snapshot to create a local file."
            ).into());
        }
    });

    let warnings_window = window.as_weak();
    window.on_warnings_requested(move || {
        if let Some(window) = warnings_window.upgrade() {
            let warnings = window.get_warnings_text();
            window.set_status_text(warnings);
        }
    });

    window.run()?;
    Ok(())
}
