mod theme_mode;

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

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let window = MainWindow::new()?;
    let initial_theme = theme_mode::load();
    window.set_dark_mode(initial_theme.is_dark());

    let theme_window = window.as_weak();
    window.on_theme_mode_changed(move |dark| {
        let mode = if dark { theme_mode::ThemeMode::Dark } else { theme_mode::ThemeMode::Light };
        if let Err(error) = theme_mode::save(mode) {
            if let Some(window) = theme_window.upgrade() {
                window.set_status_text(
                    format!("Theme changed for this session but could not be saved: {error}").into()
                );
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
    window.on_export_requested(move || {
        let message = match export_snapshot() {
            Ok(path) => format!("Снимок сохранён: {}", path),
            Err(error) => format!("Экспорт снимка не выполнен: {}", error),
        };
        if let Some(window) = export_window.upgrade() {
            window.set_status_text(message.into());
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
            window.set_status_text(
                "UDB detail view loaded from the last normalized hardware snapshot. No device changes were requested."
                    .into(),
            );
        }
    });

    let packages_window = window.as_weak();
    window.on_packages_requested(move || {
        if let Some(window) = packages_window.upgrade() {
            window.set_status_text(
                "Пакеты и обновления · API проверки и установки пакетов не подключён. Системных изменений не выполнялось."
                    .into(),
            );
        }
    });

    let latency_window = window.as_weak();
    window.on_latency_requested(move || {
        if let Some(window) = latency_window.upgrade() {
            window.set_status_text(
                "Лаборатория задержек · ETW/DPC/ISR провайдер ещё не подключён; значения не подменяются."
                    .into(),
            );
        }
    });

    let snapshots_window = window.as_weak();
    window.on_snapshots_requested(move || {
        if let Some(window) = snapshots_window.upgrade() {
            window.set_status_text(
                "Snapshot & Recovery · история сохранённых снимков ещё не подключена. Используйте Export snapshot для создания локального файла."
                    .into(),
            );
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
