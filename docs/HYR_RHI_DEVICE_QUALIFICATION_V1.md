# HYR RHI device qualification — OPlague v1

**Owner:** OPlague device/driver compatibility inspection  
**Consumer:** DAK graphics provider; HYR renderer-neutral interface  
**Status:** inspection and evidence boundary, not a driver installer or GPU runtime.

## Purpose

OPlague contributes device and driver compatibility evidence to a proposed HYR RHI rollout. It reports observed adapter identity, driver/package version, platform/API exposure and known compatibility findings. It does not install, replace, patch or load a kernel driver.

## Evidence record

Each report should include:
- device vendor/device identity and hardware generation;
- OS build, architecture and driver package version;
- exposed Vulkan/D3D12 capability/feature level;
- required extension/feature gaps;
- device-loss or presentation failures observed;
- test tool and provider version;
- timestamp, test environment and evidence provenance.

Do not infer support from marketing labels or descriptor-only API flags.

## Integration rule

DAK owns enumeration, device handles, queues, surfaces and provider execution. OPlague may produce a signed/traceable compatibility report consumed by Builder-UPT or SAM qualification gates. HYR remains independent of OPlague at runtime.

## Acceptance

A compatibility record must be schema-valid, tied to a concrete provider/device generation, distinguish observed from inferred fields, and carry reproducible test evidence. Unsupported features fail closed rather than silently selecting an incomplete renderer.
