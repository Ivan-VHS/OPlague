slint::include_modules!();

use oplague_core::{BusType, InventorySnapshot};
use oplague_manager::DashboardStatus;
use slint::ComponentHandle;
use std::fs::OpenOptions;
use std::io::Write;
use std::time::{SystemTime, UNIX_EPOCH};

fn bus_label(bus: oplague_core::BusType) -> &'static str {
    match bus {
        oplague_core::BusType::Pci => "PCI / PCIe",
        oplague_core::BusType::Usb => "USB",
        oplague_core::BusType::Hid => "HID",
        oplague_core::BusType::Acpi => "ACPI",
        oplague_core::BusType::Audio => "Audio",
        oplague_core::BusType::Network => "Network",
        oplague_core::BusType::Unknown => "Unknown bus",
    }
}

fn status_label(status: oplague_core::DeviceStatus) -> &'static str {
    match status {
        oplague_core::DeviceStatus::Present => "Present",
        oplague_core::DeviceStatus::Problem => "Problem reported by provider",
        oplague_core::DeviceStatus::Unknown => "Unknown",
    }
}

fn signature_label(signature: oplague_core::SignatureState) -> &'static str {
    match signature {
        oplague_core::SignatureState::Verified => "Verified",
        oplague_core::SignatureState::Invalid => "Invalid",
        oplague_core::SignatureState::Unknown => "Unknown / not verified",
    }
}

/// Render the complete provider snapshot, preserving evidence limitations.
/// The UI never derives a health score from a partial device inventory.
fn inventory_text(snapshot: &oplague_core::InventorySnapshot) -> (String, String) {
    let coverage = if snapshot.coverage_complete {
        "полное покрытие заявленных классов"
    } else {
        "частичное покрытие"
    };

    let summary = if !snapshot.supported {
        format!("{} · адаптер недоступен", snapshot.platform)
    } else {
        format!(
            "{} устройств · {} · {}",
            snapshot.devices.len(),
            snapshot.platform,
            coverage
        )
    };

    let mut lines = vec![
        format!("Платформа: {}", snapshot.platform),
        format!(
            "Статус адаптера: {}",
            if snapshot.supported { "доступен" } else { "недоступен" }
        ),
        format!("Покрытие: {}", coverage),
        format!("Всего записей устройств: {}", snapshot.devices.len()),
        String::new(),
    ];

    if snapshot.devices.is_empty() {
        lines.push(if snapshot.supported {
            "Провайдер не вернул устройств. Это не доказывает отсутствие оборудования.".to_owned()
        } else {
            "Для этой платформы пока нет работающего аппаратного провайдера.".to_owned()
        });
    } else {
        for (index, device) in snapshot.devices.iter().enumerate() {
            let driver = match &device.driver {
                Some(binding) => format!(
                    "{} · версия: {} · подпись: {}",
                    binding.name,
                    binding.version.as_deref().unwrap_or("неизвестна"),
                    signature_label(binding.signature)
                ),
                None => "драйвер не определён провайдером".to_owned(),
            };
            let ids = if device.hardware_ids.is_empty() {
                "не предоставлены".to_owned()
            } else {
                device.hardware_ids.join(", ")
            };

            lines.push(format!(
                "{}. {}\n   Шина: {} · Состояние: {}\n   Instance ID: {}\n   Hardware ID: {}\n   Driver: {}",
                index + 1,
                device.friendly_name,
                bus_label(device.bus),
                status_label(device.status),
                device.instance_id,
                ids,
                driver
            ));
            lines.push(String::new());
        }
    }

    if !snapshot.warnings.is_empty() {
        lines.push("Ограничения и предупреждения провайдера:".to_owned());
        for warning in &snapshot.warnings {
            lines.push(format!("• {warning}"));
        }
        lines.push(String::new());
    }

    lines.push(
        "Только чтение: эта операция не меняла конфигурацию устройств и не устанавливала драйверы."
            .to_owned(),
    );
    if !snapshot.coverage_complete {
        lines.push(
            "Индекс здоровья не рассчитывается: покрытие инвентаризации не подтверждено как полное."
                .to_owned(),
        );
    }

    (summary, lines.join("\n"))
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
        let path =
            std::env::temp_dir().join(format!("oplague-inventory-{timestamp}-{attempt}.txt"));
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

fn dashboard_message(detail: String) -> String {
    let manager = oplague_manager::DashboardStatus::local_defaults();
    format!("{detail}\n\n{}", manager.summary())
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let window = MainWindow::new()?;
    let initial = oplague_hardware::discover();
    let (summary, detail) = inventory_text(&initial);
    window.set_devices_summary(summary.into());
    window.set_status_message(dashboard_message(detail).into());

    let scan_window = window.as_weak();
    window.on_scan_requested(move || {
        let snapshot = oplague_hardware::discover();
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
    window.on_overview_requested(move || {
        let snapshot = oplague_hardware::discover();
        if let Some(window) = overview_window.upgrade() {
            apply_snapshot(&window, &snapshot);
        }
    });

    let topology_window = window.as_weak();
    window.on_topology_requested(move || {
        if let Some(window) = topology_window.upgrade() {
            let message = format!(
                "Топология шин · PCI: {} · USB: {} · всего: {}. Данные получены последним сканированием.",
                window.get_pci_count(),
                window.get_usb_count(),
                window.get_device_count()
            );
            window.set_status_text(message.into());
        }
    });

    let udb_window = window.as_weak();
    window.on_udb_requested(move || {
        if let Some(window) = udb_window.upgrade() {
            window.set_status_text(
                "UDB · нормализованная модель устройств доступна только для чтения; управляющие операции не подключены."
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

#[cfg(test)]
mod tests {
    use super::inventory_text;
    use oplague_core::{BusType, DeviceStatus, HardwareDevice, InventorySnapshot};

    #[test]
    fn inventory_text_keeps_every_device_and_provenance_field() {
        let mut snapshot = InventorySnapshot::empty("Test OS", true);
        snapshot.coverage_complete = false;
        for index in 0..7 {
            snapshot.devices.push(HardwareDevice {
                instance_id: format!("PCI\\BUS_{index}"),
                friendly_name: format!("Adapter {index}"),
                bus: BusType::Pci,
                hardware_ids: vec![format!("PCI\\VEN_1234&DEV_{index:04X}")],
                driver: None,
                status: DeviceStatus::Present,
            });
        }

        let (summary, detail) = inventory_text(&snapshot);
        assert!(summary.contains("7 устройств"));
        assert!(detail.contains("Adapter 0"));
        assert!(detail.contains("Adapter 6"));
        assert!(detail.contains("PCI\\VEN_1234&DEV_0006"));
        assert!(detail.contains("частичное покрытие"));
        assert!(detail.contains("Индекс здоровья не рассчитывается"));
    }

    #[test]
    fn unsupported_provider_is_not_presented_as_an_empty_inventory() {
        let mut snapshot = InventorySnapshot::empty("Windows", false);
        snapshot
            .warnings
            .push("SetupAPI provider unavailable".to_owned());

        let (summary, detail) = inventory_text(&snapshot);
        assert!(summary.contains("адаптер недоступен"));
        assert!(detail.contains("SetupAPI provider unavailable"));
        assert!(detail.contains("нет работающего аппаратного провайдера"));
    }
}
