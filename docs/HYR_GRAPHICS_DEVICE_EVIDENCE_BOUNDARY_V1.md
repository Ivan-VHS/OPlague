# HYR graphics-device evidence boundary v1

**Owner:** OPlague inspection and compatibility evidence  
**Consumer:** HopeYouRise host/backend selection  
**Mode:** read-only observation

## Question OPlague may answer

OPlague may assemble a bounded observation of the graphics environment from existing Windows device inventory and declared driver/package metadata. The result may inform a human or a separate backend selector whether a target has a named adapter and a documented driver package.

A report should distinguish:
- device identity: normalized PCI vendor/device/subsystem IDs where available;
- driver evidence: provider, version, INF/package identity and source of each field;
- declared API support: only values present in trusted inventory or an explicit runtime probe result;
- provenance: observation time, host build, source API and whether a value is declared, probed or inferred;
- limitations: fields absent, stale or unavailable.

## Forbidden inference

A compatible device ID does not prove a working GPU. An INF file does not prove that its driver is installed or loaded. A package inspection does not prove that Vulkan, Direct3D 12, OpenGL or a particular shader feature works. A software renderer result is not GPU evidence.

## Non-mutating boundary

The HYR evidence workflow must not:
- install, update, enable, disable or remove a driver;
- write registry values, firmware, device settings or graphics preferences;
- execute an inspected package, INF command or driver payload;
- enumerate or probe hardware through an undocumented side effect;
- infer a backend capability from a device name alone.

The report is evidence for review, not permission to execute or modify a device.

## HYR backend admission

A hardware backend may be advertised only after its own runtime provider reports an API/version and required features, creates resources, submits a bounded frame, handles surface/device loss and passes conformance on that target. OPlague's inventory report may accompany that evidence but cannot replace it.

## Suggested regression cases

Unknown device ID, duplicate device record, stale driver version, package metadata mismatch, absent feature declaration and unsupported adapter state must all remain unresolved/unknown rather than being upgraded to a success claim.
