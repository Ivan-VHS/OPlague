# OPlague / OPLAG Software GPU v2 Evidence Contract

OPlague is the read-only evidence consumer for the Pytyliki software GPU. It does not own GPU execution or load a driver. Pytyliki is the native execution owner; Reaper \`.rpr\` validates the model/profile and workload admission policy; OPlague may inspect an exported runtime report as untrusted local evidence.

\`duck-software-gpu-v2.oplag\` is a declarative OPLAG v2 resource plan for CPU worker pools and a local submission queue. OPLAG compilation produces a static, deterministic manifest only. It does not provision cloud infrastructure, launch workers, access a provider API, connect to a network or install drivers. The word "GPU" in a service name is a workload label, not evidence of a physical GPU.

## Evidence invariants

A Pytyliki v2 report must identify the model profile, selected N-2 product generation, model reference values, CPU execution backend, logical VRAM capacity, host-RAM budget and actual allocated RAM separately. The following claims are mandatory:

- \`physical_vram_bytes\` is \`0\`.
- \`hardware_accelerated\` is \`false\`.
- \`host_memory_backed\` is \`true\`.
- \`controls_performed\` is \`false\`.
- nominal core/clock/bandwidth values are reference catalogue metadata only.

A report digest proves only byte identity. It does not prove the runtime publisher, integrity of the executing process, hardware authenticity or benchmark performance. A report must never be described as a signed attestation or a real GPU inventory observation.

## N-2 model choices

- NVIDIA GeForce RTX 3090 / Ampere / RTX 30 product family.
- AMD Radeon RX 6950 XT / RDNA 2 / RX 6000 product family.

The family catalogue sequence is recorded in Reaper's versioned \`.rpr\` policy and Pytyliki's C API. OPlague's OPL \`.opl\` inspection language remains distinct from OPLAG \`.oplag\` static cloud/resource planning.
