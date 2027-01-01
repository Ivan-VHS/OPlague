# DAK appearance adapter — Ivan-VHS/OPlague

Scope: device inventory, driver report and security inspection views.

Signal Gold, Ivory and Blackline tokens are available as a prepared-opt-in presentation layer. The inspection UI must import `theme.css` and set `data-dak-theme` on its root before these styles take effect. Security, driver and device status must remain based on inspected evidence.

Guard: Does not install drivers, change device state, elevate permissions or perform remediation.

Test: `node --test integrations/dak-appearance/adapter.test.mjs`. Canonical DAK theme contract: https://github.com/Ivan-VHS/DAK/blob/main/distribution/dak-appearance-theme-contract.v1.json
