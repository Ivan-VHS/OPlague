mod ui {
    // Slint generates a narrow FFI adapter that carries its own unsafe lint allowances.
    // Keep that generated module isolated; authored application code remains denied.
    #![allow(unsafe_code)]
    slint::include_modules!();
}

use ui::MainWindow;
use slint::ComponentHandle;

use oplague_core::InventorySnapshot;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::thread;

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
            "Сканирование завершено; проверьте доступность sysfs и подключение оборудования."
                .to_owned(),
        );
    }

    let names = snapshot
        .devices
        .iter()
        .take(5)
        .map(|device| format!("• {}", device.friendly_name))
        .collect::<Vec<_>>()
        .join("\n");
    let overflow = snapshot.devices.len().saturating_sub(5);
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

fn try_start_scan(scan_running: &AtomicBool) -> bool {
    scan_running
        .compare_exchange(false, true, Ordering::AcqRel, Ordering::Acquire)
        .is_ok()
}

fn finish_scan(scan_running: &AtomicBool) {
    scan_running.store(false, Ordering::Release);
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
            let (summary, detail) = match result {
                Ok(snapshot) => inventory_text(&snapshot),
                Err(_) => (
                    "Сканирование не завершено".to_owned(),
                    "Адаптер неожиданно завершился. Системные настройки не изменялись.".to_owned(),
                ),
            };
            let callback_gate = Arc::clone(&worker_gate);

            if slint::invoke_from_event_loop(move || {
                if let Some(ui) = worker_window.upgrade() {
                    ui.set_devices_summary(summary.into());
                    ui.set_status_message(detail.into());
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
    let scan_running = Arc::new(AtomicBool::new(false));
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

        let (summary, detail) = inventory_text(&snapshot);
        assert_eq!(summary, "Адаптер недоступен");
        assert_eq!(detail, "provider unavailable");
        assert!(snapshot.devices.is_empty());
    }

    #[test]
    fn inventory_summary_is_bounded_and_reports_overflow() {
        let mut snapshot = InventorySnapshot::empty("test", true);
        for index in 0..7 {
            snapshot.devices.push(oplague_core::HardwareDevice {
                instance_id: format!("device-{index}"),
                friendly_name: format!("Device {index}"),
                bus: oplague_core::BusType::Usb,
                hardware_ids: Vec::new(),
                driver: None,
                status: oplague_core::DeviceStatus::Present,
            });
        }

        let (summary, detail) = inventory_text(&snapshot);
        assert_eq!(summary, "7 устройств обнаружено (+ ещё 2)");
        assert!(detail.contains("Device 0"));
        assert!(detail.contains("Device 4"));
        assert!(!detail.contains("Device 5"));
        assert!(detail.contains("Только чтение"));
    }
}
