# OPlague — FAQ

## Does OPlague install or update drivers?
No. OPlague is an inspection and evidence tool. It does not install, remove, enable, disable, or load drivers, execute package payloads, or flash firmware.

## Why is live device inventory unavailable on my operating system?
Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows are separate and may run on supported hosts.

## Does a matching hardware ID prove compatibility?
No. It identifies a candidate relation for manual review. It does not establish complete hardware or operating-system compatibility.

## Does a valid digital signature mean a driver is safe?
No. Signature inspection reports signer/signature/timestamp metadata. A valid signature is not a malware verdict or safety guarantee.

## What is UDRV?
UDRV v1 is a versioned package manifest and file-integrity metadata contract. It is not a driver installer or loader.

## What can an OPL plan do?
The supported OPL v1 path is a typed, bounded, workspace-confined inspection plan. It is not arbitrary host-code execution.

## Can the Rust/Slint desktop do everything the Python Workbench can?
Do not assume that. The repository documents distinct application and adapter surfaces; check the feature matrix for current parity.

## How should I handle an unknown package?
Treat it as untrusted input. Review provenance, parser warnings, resource-limit outcomes, hashes, and signature metadata. Never execute the inspected payload as part of an inspection workflow.
