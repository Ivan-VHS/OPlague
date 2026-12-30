# Native GPU backend evidence v2

OPlague accepts a bounded, read-only provider inventory emitted by Pytyliki's pytyliki-gpu-probe executable. The input format is pytyliki.gpu-backend-inventory.v1; the evidence result is oplage.gpu-backend-evidence.v1.

## Export and inspection

Run the probe from a Pytyliki build:

~~~sh
./build/pytyliki-gpu-probe > pytyliki-gpu-backend-report.json
~~~

On Windows:

~~~powershell
.\build\Release\pytyliki-gpu-probe.exe | Out-File -Encoding utf8 pytyliki-gpu-backend-report.json
~~~

Validate the report from the OPlague repository root:

~~~sh
python -m tools.gpu_backend_evidence \
  --input pytyliki-gpu-backend-report.json \
  --output dist/gpu-backend-evidence.json
~~~

The OPL example at examples/softgpu/inspect_native_inventory.opl checks the same identity, provider counts, CPU limits, CUDA availability, Vulkan type, D3D12 hardware/WARP flags and controls_performed invariant through the existing OPL v1 typed config reader.

The example's workspace root is relative to the .opl file. Copy the generated report beside the example before running it:

~~~sh
cp pytyliki-gpu-backend-report.json examples/softgpu/pytyliki-gpu-backend-report.json
python -m oplague.lang check examples/softgpu/inspect_native_inventory.opl
python -m oplague.lang run examples/softgpu/inspect_native_inventory.opl --output dist/gpu-backend-opl-report.json
~~~

## Evidence semantics

The validator rejects contradictory device claims. It separately records compiled SDK/provider status, actual provider availability, hardware acceleration and software adapters. WARP and Vulkan CPU software providers never count as hardware acceleration. CUDA is counted as hardware only after the CUDA Driver API opens a device.

The report and digest are not publisher attestation. SHA-256 detects byte changes when the digest is compared with the received bytes; it does not prove the probe binary was built by Pytyliki. The evidence does not certify benchmark performance, driver quality or full shader/pipeline conformance.

No clocks, voltage, fan settings, device state, driver packages or kernel state are read or changed by this validator. No driver installation or device control is authorized.

## Tests

Run the focused Python tests:

~~~sh
python -m unittest tests.test_gpu_backend_evidence
~~~

Replace the checked-in JSON example fixture with a real report before treating the values as host observations.
