# HYR editor GPU qualification boundary v1

**Task:** 2027-01-01-hyr-zig-native-profile  
**Owner:** OPlague device and driver evidence  
**Consumer:** HopeYouRise editor renderer roadmap  
**Privilege level:** read-only inventory; no device mutation

## Current state

HopeYouRise Studio currently presents the C17 CPU ARGB8888 reference renderer. The editor bridge does not create a Vulkan/D3D12/Metal/WebGPU device, open a swapchain or upload GPU resources. This document is a qualification contract for a future provider, not evidence that one exists.

## Read-only inventory record

A candidate GPU provider may be considered only with a collected record containing:

- host OS and architecture;
- adapter vendor/device identifiers and display name;
- driver package version and date;
- API and feature-level versions reported by the official runtime;
- available queue/presentation support where the API permits read-only enumeration;
- adapter selection policy and the exact target machine class;
- tool versions, inventory timestamp and source provenance;
- SHA-256 of the resulting inventory record.

The record must distinguish reported, probed and runtime-qualified. An adapter name or advertised API version is only reported.

## Admission gates for a future renderer

1. API loader and driver provenance are recorded.
2. Device creation is attempted only by an explicit user-space host provider with user permission.
3. Surface creation and resize are tested through the Duck host boundary.
4. Resource lifetime, synchronization, device-lost and recovery paths have native tests.
5. Rendering output is compared against deterministic HYR reference fixtures.
6. Target captures include frame-time percentiles and memory use.
7. Failure leaves the CPU reference renderer available.

## Forbidden conclusions

- A device inventory does not mean the HYR renderer supports that API.
- Driver installation or update is never an editor-side qualification step.
- OPlague does not provide game-engine device access, authorization tokens or a privileged path.
- Do not label a provider implemented until it creates, renders, presents, handles resize and recovers from device loss on a measured target.

## Acceptance

The inventory contract is accepted when all evidence fields are present and the record clearly states whether the information is merely reported, runtime-probed or fully target-qualified. No privileged action is part of this task.
