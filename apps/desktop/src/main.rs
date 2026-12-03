slint::include_modules!();

use slint::ComponentHandle;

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

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let window = MainWindow::new()?;

    let initial = oplague_hardware::discover();
    let (summary, detail) = inventory_text(&initial);
    window.set_devices_summary(summary.into());
    window.set_status_message(detail.into());

    let weak_window = window.as_weak();
    window.on_scan_requested(move || {
        let snapshot = oplague_hardware::discover();
        let (summary, detail) = inventory_text(&snapshot);
        if let Some(window) = weak_window.upgrade() {
            window.set_devices_summary(summary.into());
            window.set_status_message(detail.into());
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
