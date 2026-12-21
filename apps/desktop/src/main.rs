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
            "Сканирование завершено; проверьте доступность системного инвентаризатора.".to_owned(),
        );
    }

    let names = snapshot
        .devices
        .iter()
        .take(12)
        .map(|device| format!("• {}", device.friendly_name))
        .collect::<Vec<_>>()
        .join("\n");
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
    window.set_status_message(
        format!(
            "{} · {} · coverage complete: {}",
            snapshot.platform, provider_state, snapshot.coverage_complete
        )
        .into(),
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
            window.set_status_message(message.into());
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
            window.set_status_message(message.into());
        }
    });

    let udb_window = window.as_weak();
    window.on_udb_requested(move || {
        if let Some(window) = udb_window.upgrade() {
            window.set_status_message(
                "UDB · нормализованная модель устройств доступна только для чтения; управляющие операции не подключены."
                    .into(),
            );
        }
    });

    let packages_window = window.as_weak();
    window.on_packages_requested(move || {
        if let Some(window) = packages_window.upgrade() {
            window.set_status_message(
                "Пакеты и обновления · API проверки и установки пакетов не подключён. Системных изменений не выполнялось."
                    .into(),
            );
        }
    });

    let latency_window = window.as_weak();
    window.on_latency_requested(move || {
        if let Some(window) = latency_window.upgrade() {
            window.set_status_message(
                "Лаборатория задержек · ETW/DPC/ISR провайдер ещё не подключён; значения не подменяются."
                    .into(),
            );
        }
    });

    let snapshots_window = window.as_weak();
    window.on_snapshots_requested(move || {
        if let Some(window) = snapshots_window.upgrade() {
            window.set_status_message(
                "Time DAK · история сохранённых снимков ещё не подключена. Используйте Export snapshot для создания локального файла."
                    .into(),
            );
        }
    });

    let warnings_window = window.as_weak();
    window.on_warnings_requested(move || {
        if let Some(window) = warnings_window.upgrade() {
            let warnings = window.get_warnings_text();
            window.set_status_message(warnings);
        }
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
