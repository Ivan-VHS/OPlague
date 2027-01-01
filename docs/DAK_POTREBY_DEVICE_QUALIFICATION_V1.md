# DAK / Potreby device qualification evidence v1

**Owner:** OPlague — device inventory, driver-package inspection and compatibility evidence.  
**Consumer:** DAK trusted host providers for display and input.  
**Schema:** `DAK_POTREBY_DEVICE_EVIDENCE_V1.schema.json`.

## What OPlague contributes

OPlague can inspect the host's display, GPU, keyboard and game-controller inventory and preserve evidence about matching driver packages. It does not grant a game a device handle and does not convert a matching hardware ID into a compatibility certification.

## Required evidence

Every candidate record identifies the device class, normalized hardware IDs, current device state, driver package identity and signature-validation result. Evidence distinguishes:

- device observed;
- driver package present;
- package signature checked;
- package/device match observed;
- host provider integration tested;
- device path qualified on a declared machine.

Only the last state can support a host-specific qualification statement, and it must include an exact provider build and hardware test receipt. A catalogue match alone remains advisory.

## Potreby session boundary

Potreby consumes normalized input events and a host-owned presentation surface. The game does not enumerate devices, load driver packages, issue IOCTLs, map BARs or access raw device nodes. DAK's trusted input/graphics providers own those operations and can revoke a session when a device is removed or reset.

This evidence contract is read-only. It does not install, bind, enable, disable or update a driver. Audio devices remain under VentuSample ownership and are not part of the game-session capability grant.
