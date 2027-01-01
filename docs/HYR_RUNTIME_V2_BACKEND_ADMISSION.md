# HYR runtime v2 graphics/backend admission

**Task:** `2027-01-01-hyr-reaper-runtime-expansion-v2`  
**Owner:** OPlague — device/driver inventory and backend trust boundary.

## Admission layers

1. **Declared:** a Reaper frame graph validates, with unique resource IDs, declared producers and acyclic dependencies.
2. **Discovered:** the Duck/user-space host reports a device and supported API through a read-only inventory contract.
3. **Created:** the provider creates a device, queues and required resource formats without claiming presentation success.
4. **Presented:** the provider submits a frame and reports an actual presentation receipt.
5. **Qualified:** conformance, device-loss, resize, resource lifetime and target-specific tests pass.

A frame-graph descriptor is not proof of a physical GPU or hardware acceleration. A HopeYouRise runtime revision is not admitted as a qualified backend merely because its headers or descriptors parse.

## Required provider receipt

- backend and API version;
- adapter identity, driver version and target;
- capabilities actually queried (graphics/compute/present);
- resource format and dimension limits;
- device generation and surface generation;
- create/submit/present status;
- device-loss/reset status;
- validation layer result and source commit.

## Fail-closed cases

Reject a device-generation mismatch, an undeclared resource read, a resource with multiple writers, an unresolved transient read, a graph cycle, an unsupported format, an unknown queue, or a stale presentation surface.

No compiler or engine process receives driver-administration or kernel privileges. A signed driver package proves publisher provenance, not correct runtime behavior.

## Current maturity

The Reaper frame-graph validator is a CPU-side contract. No new Vulkan, Direct3D 12, Metal or WebGPU device provider is claimed by this task.


## Engine revision evidence

The canonical reusable runtime is `Ivan-VHS/HopeYouRise` (`engine/hyr`). For a backend admission review, identify that exact source SHA and keep its engine receipts separate from this repository's device/driver evidence. A green C17 build or minimal consumer smoke test proves API/build integration only; it does not prove device creation, presentation, hardware acceleration or GPU qualification.
