const UI: &str = include_str!("../ui/app.slint");

#[test]
fn slint_exposes_the_native_inventory_contract_to_rust() {
    for property in [
        "device-count",
        "pci-count",
        "usb-count",
        "scan-summary",
        "device-list",
        "warnings-text",
        "status-text",
    ] {
        assert!(UI.contains(&format!("property <string> {property}")), "{property}");
    }

    for callback in [
        "scan-requested",
        "export-requested",
        "overview-requested",
        "topology-requested",
        "udb-requested",
        "packages-requested",
        "latency-requested",
        "snapshots-requested",
        "warnings-requested",
    ] {
        assert!(UI.contains(&format!("callback {callback}()")), "{callback}");
    }
}

#[test]
fn right_inspector_keeps_inventory_and_read_only_policy_visible() {
    assert!(UI.contains("ИНСПЕКТОР"));
    assert!(UI.contains("root.device-count"));
    assert!(UI.contains("root.pci-count"));
    assert!(UI.contains("root.usb-count"));
    assert!(UI.contains("root.warnings-text"));
    assert!(UI.contains("LOCAL · READ ONLY · NO DRIVER WRITES"));
}

#[test]
fn wide_and_compact_shells_use_one_navigation_rail_each() {
    assert!(UI.contains("if root.width >= 1180px: Rectangle"));
    assert!(UI.contains("if root.width < 1180px: Rectangle"));
    assert!(!UI.contains("#605F5E"));
    assert!(!UI.contains("#0A2463"));
    assert!(UI.contains("background: root.action-enabled ? #FFD600 : #151B22;"));
    assert!(UI.contains("color: root.action-enabled ? #080808 : #B8B8B8;"));
    assert!(UI.contains("color: #725B00;"));
    assert!(UI.contains("color: #303A43;"));
    assert!(UI.contains("color: #AAB4BD;"));
}
