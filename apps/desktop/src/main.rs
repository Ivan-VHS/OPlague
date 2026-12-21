mod ui {
    // Slint generates a narrow FFI adapter that carries its own unsafe lint allowances.
    // Keep that generated module isolated; authored application code remains denied.
    #![allow(unsafe_code)]
    slint::include_modules!();
}

use ui::MainWindow;
use slint::ComponentHandle;
use std::fs::OpenOptions;
use std::io::Write;
use std::time::{SystemTime, UNIX_EPOCH};

use oplague_core::{BusType, InventorySnapshot};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::thread;

struct InventoryView {
    summary: String,
    detail: String,
    topology_summary: String,
    topology_details: String,
    normalized_devices: String,
    diagnostics: String,
}

fn bus_label(bus: BusType) -> &'static str {
    match bus {
        BusType::Pci => "PCI / PCIe",
        BusType::Usb => "USB",
        BusType::Hid => "HID",
        BusType::Acpi => "ACPI",
        BusType::Audio => "Audio",
        BusType::Network => "Network",
        BusType::Unknown => "Unknown",
    }
}

fn inventory_view(snapshot: &InventorySnapshot) -> InventoryView {
    let provider_state = if snapshot.supported {
        "Поддерживается текущим адаптером"
    } else {
        "Адаптер для платформы не подключён"
    };

    let summary = if !snapshot.supported {
        "Адаптер недоступен".to_owned()
    } else if snapshot.devices.is_empty() {
        "Устройства не обнаружены".to_owned()
    } else {
        "provider unavailable"
    };

    let detail = if snapshot.devices.is_empty() {
        if snapshot.supported {
            "Сканирование завершено; провайдер не вернул устройств.".to_owned()
        } else {
            snapshot
                .warnings
                .first()
                .cloned()
                .unwrap_or_else(|| "Системный адаптер этой платформы ещё не подключён.".to_owned())
        }
    } else {
        let names = snapshot
            .devices
            .iter()
            .take(5)
            .map(|device| format!("• {}", device.friendly_name))
            .collect::<Vec<_>>()
            .join("\n");
        let overflow = snapshot.devices.len().saturating_sub(5);
        let suffix = if overflow > 0 {
            format!("\n… ещё {overflow}")
        } else {
            String::new()
        };
        format!("{names}{suffix}\n\nТолько чтение: конфигурация и драйверы не изменялись.")
    };

    let buses = [
        BusType::Pci,
        BusType::Usb,
        BusType::Hid,
        BusType::Acpi,
        BusType::Audio,
        BusType::Network,
        BusType::Unknown,
    ];
    let topology_summary = format!(
        "{} · {} записей · покрытие {}",
        snapshot.platform,
        snapshot.devices.len(),
        if snapshot.coverage_complete { "полное" } else { "неполное" }
    );
    let topology_details = buses
        .iter()
        .map(|bus| {
            let count = snapshot
                .devices
                .iter()
                .filter(|device| device.bus == *bus)
                .count();
            format!("{}: {}", bus_label(*bus), count)
        })
        .collect::<Vec<_>>()
        .join("\n");

    let normalized_devices = if snapshot.devices.is_empty() {
        "Нет записей устройств для нормализации. Выполните сканирование или проверьте доступность адаптера."
            .to_owned()
    } else {
        let rows = snapshot
            .devices
            .iter()
            .take(25)
            .map(|device| {
                let hardware_ids = if device.hardware_ids.is_empty() {
                    "не предоставлены".to_owned()
                } else {
                    device.hardware_ids.join(", ")
                };
                let driver = device
                    .driver
                    .as_ref()
                    .map(|binding| {
                        format!(
                            "{} · version={} · signature={:?}",
                            binding.name,
                            binding.version.as_deref().unwrap_or("unknown"),
                            binding.signature
                        )
                    })
                    .unwrap_or_else(|| "сведения о привязке драйвера отсутствуют".to_owned());

                format!(
                    "• {}\n  Instance: {}\n  Bus: {} · Status: {:?}\n  Hardware IDs: {}\n  Driver: {}",
                    device.friendly_name,
                    device.instance_id,
                    bus_label(device.bus),
                    device.status,
                    hardware_ids,
                    driver
                )
            })
            .collect::<Vec<_>>()
            .join("\n\n");
        let remaining = snapshot.devices.len().saturating_sub(25);
        if remaining == 0 {
            rows
        } else {
            format!("{rows}\n\n… ещё {remaining} записей не показано")
        }
    };

    let warning_text = if snapshot.warnings.is_empty() {
        "Предупреждений от адаптера нет.".to_owned()
    } else {
        let visible = snapshot
            .warnings
            .iter()
            .take(12)
            .map(|warning| format!("• {warning}"))
            .collect::<Vec<_>>()
            .join("\n");
        let remaining = snapshot.warnings.len().saturating_sub(12);
        if remaining == 0 {
            visible
        } else {
            format!("{visible}\n… ещё {remaining} предупреждений")
        }
    };
    let diagnostics = format!(
        "Платформа: {}\nСостояние провайдера: {}\nУстройств получено: {}\nПолнота покрытия: {}\nПредупреждения: {}\n\n{}\n\nОценка здоровья не рассчитывается без полного набора доказательств.",
        snapshot.platform,
        provider_state,
        snapshot.devices.len(),
        if snapshot.coverage_complete { "полное" } else { "неполное / не подтверждено" },
        snapshot.warnings.len(),
        warning_text
    );

    InventoryView {
        summary,
        detail,
        topology_summary,
        topology_details,
        normalized_devices,
        diagnostics,
    }
}

fn failed_inventory_view(message: &str) -> InventoryView {
    let unavailable = format!("Нет данных: {message}");
    InventoryView {
        summary: "Сканирование не завершено".to_owned(),
        detail: unavailable.clone(),
        topology_summary: unavailable.clone(),
        topology_details: "Топология недоступна без результата сканирования.".to_owned(),
        normalized_devices: "Нормализованные записи недоступны без результата сканирования."
            .to_owned(),
        diagnostics: unavailable,
    }
}

fn try_start_scan(scan_running: &AtomicBool) -> bool {
    scan_running
        .compare_exchange(false, true, Ordering::AcqRel, Ordering::Acquire)
        .is_ok()
}

fn finish_scan(scan_running: &AtomicBool) {
    scan_running.store(false, Ordering::Release);
}

fn apply_inventory_view(window: &MainWindow, view: InventoryView) {
    window.set_devices_summary(view.summary.into());
    window.set_status_message(view.detail.into());
    window.set_topology_summary(view.topology_summary.into());
    window.set_topology_details(view.topology_details.into());
    window.set_normalized_devices(view.normalized_devices.into());
    window.set_diagnostics_summary(view.diagnostics.into());
}

fn request_inventory_refresh(
    window: slint::Weak<MainWindow>,
    scan_running: Arc<AtomicBool>,
) {
    if !try_start_scan(&scan_running) {
        return;
    }

    if let Some(ui) = window.upgrade() {
        ui.set_scan_busy(true);
        ui.set_status_message("Сканирование локальных устройств…".into());
    }

    let worker_window = window.clone();
    let worker_gate = Arc::clone(&scan_running);
    let worker = thread::Builder::new()
        .name("oplag-hardware-scan".to_owned())
        .spawn(move || {
            let result = std::panic::catch_unwind(oplague_hardware::discover);
            let view = match result {
                Ok(snapshot) => inventory_view(&snapshot),
                Err(_) => failed_inventory_view(
                    "адаптер неожиданно завершился; системные настройки не изменялись.",
                ),
            };
            let callback_gate = Arc::clone(&worker_gate);

            if slint::invoke_from_event_loop(move || {
                if let Some(ui) = worker_window.upgrade() {
                    apply_inventory_view(&ui, view);
                    ui.set_scan_busy(false);
                }
                finish_scan(&callback_gate);
            })
            .is_err()
            {
                finish_scan(&worker_gate);
            }
        });

    if let Err(error) = worker {
        finish_scan(&scan_running);
        if let Some(ui) = window.upgrade() {
            ui.set_scan_busy(false);
            ui.set_status_message(
                format!("Не удалось запустить фоновое сканирование: {error}").into(),
            );
        }
    }
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let window = MainWindow::new()?;
    let appearance = std::env::var("MORA_THEME_MODE")
        .unwrap_or_else(|_| "dark".to_owned())
        .trim()
        .to_ascii_lowercase();
    window.set_dark_mode(appearance != "light");

    let initial = oplague_hardware::discover();
    let (summary, detail) = inventory_text(&initial);
    window.set_devices_summary(summary.into());
    window.set_status_message(detail.into());

    let weak_window = window.as_weak();

    window.on_scan_requested({
        let weak_window = weak_window.clone();
        let scan_running = Arc::clone(&scan_running);
        move || request_inventory_refresh(weak_window.clone(), Arc::clone(&scan_running))
    });

    // Run the first inventory pass on the same worker path as an explicit refresh.
    request_inventory_refresh(weak_window, scan_running);
    window.run()?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use oplague_core::{DeviceStatus, DriverBinding, HardwareDevice};

    fn device(name: &str, id: &str, bus: BusType) -> HardwareDevice {
        HardwareDevice {
            instance_id: id.to_owned(),
            friendly_name: name.to_owned(),
            bus,
            hardware_ids: vec![format!("ID:{id}")],
            driver: None,
            status: DeviceStatus::Present,
        }
    }

    #[test]
    fn scan_gate_rejects_overlapping_requests_and_reopens() {
        let gate = AtomicBool::new(false);
        assert!(try_start_scan(&gate));
        assert!(!try_start_scan(&gate));
        finish_scan(&gate);
        assert!(try_start_scan(&gate));
    }

    #[test]
    fn unsupported_provider_is_reported_without_fabricated_devices() {
        let mut snapshot = InventorySnapshot::empty("test", false);
        snapshot.warnings.push("provider unavailable".to_owned());

        let view = inventory_view(&snapshot);
        assert_eq!(view.summary, "Адаптер недоступен");
        assert!(view.detail.contains("provider unavailable"));
        assert!(view.normalized_devices.contains("Нет записей"));
        assert!(view.diagnostics.contains("не подключён"));
    }

    #[test]
    fn topology_counts_only_records_returned_by_the_provider() {
        let mut snapshot = InventorySnapshot::empty("test", true);
        snapshot.devices = vec![
            device("PCI device", "pci-0", BusType::Pci),
            device("USB device", "usb-0", BusType::Usb),
            device("USB device 2", "usb-1", BusType::Usb),
        ];

        let view = inventory_view(&snapshot);
        assert!(view.topology_summary.contains("3 записей"));
        assert!(view.topology_details.contains("PCI / PCIe: 1"));
        assert!(view.topology_details.contains("USB: 2"));
        assert!(view.topology_details.contains("HID: 0"));
    }

    #[test]
    fn incomplete_inventory_never_claims_a_health_score() {
        let mut snapshot = InventorySnapshot::empty("Linux", true);
        snapshot.coverage_complete = false;
        snapshot.devices.push(device("PCI device", "pci-0", BusType::Pci));
        snapshot.warnings.push("PCI and USB only".to_owned());

        let view = inventory_view(&snapshot);
        assert!(view.diagnostics.contains("неполное / не подтверждено"));
        assert!(view.diagnostics.contains("Оценка здоровья не рассчитывается"));
        assert!(view.diagnostics.contains("PCI and USB only"));
    }

    #[test]
    fn normalized_device_view_preserves_unknown_driver_evidence() {
        let mut snapshot = InventorySnapshot::empty("test", true);
        snapshot.devices.push(device("Audio device", "audio-0", BusType::Audio));

        let view = inventory_view(&snapshot);
        assert!(view.normalized_devices.contains("Audio device"));
        assert!(view.normalized_devices.contains("ID:audio-0"));
        assert!(view.normalized_devices.contains("сведения о привязке драйвера отсутствуют"));
    }

    #[test]
    fn normalized_device_view_keeps_unknown_signature_as_unknown() {
        let mut snapshot = InventorySnapshot::empty("test", true);
        let mut item = device("Network device", "net-0", BusType::Network);
        item.driver = Some(DriverBinding {
            name: "provider-driver".to_owned(),
            version: None,
            signature: oplague_core::SignatureState::Unknown,
        });
        snapshot.devices.push(item);

        let view = inventory_view(&snapshot);
        assert!(view.normalized_devices.contains("provider-driver"));
        assert!(view.normalized_devices.contains("signature=Unknown"));
        assert!(view.normalized_devices.contains("version=unknown"));
    }

    #[test]
    fn failed_scan_does_not_reuse_stale_inventory_content() {
        let view = failed_inventory_view("provider failure");
        assert_eq!(view.summary, "Сканирование не завершено");
        assert!(view.topology_summary.contains("provider failure"));
        assert!(view.diagnostics.contains("provider failure"));
    }
}
