# OPlague software-GPU target and virtual-VRAM evidence v1

## Target catalogue

The machine-readable catalogue is catalogs/software_gpu_targets.v1.json. It keeps generation numbers vendor-local and admits the catalogue head plus the two immediately preceding generations. The selector is read-only and does not spoof PCI IDs:

~~~sh
python tools/softgpu_catalog.py --vendor nvidia
python tools/softgpu_catalog.py --vendor amd
python tools/softgpu_catalog.py --vendor nvidia --profile-id nvidia-geforce-rtx-30-ampere --model "GeForce RTX 3090"
~~~

The entries describe architecture compatibility targets only. They do not promise complete shader, CUDA, Vulkan, Direct3D, firmware, driver or game compatibility. Catalog source URLs point to official vendor architecture/compare pages.

## Virtual-VRAM evidence

Pytyliki emits the report with pl_sg_vram_write_report(). OPlague tools/softgpu_vram_evidence.py checks the schema, exact fields, 32 GiB upper bound, page alignment, host-budget accounting and explicit false/zero values for dedicated VRAM and hardware claims:

~~~sh
python tools/softgpu_vram_evidence.py \
  --input pytyliki-softgpu-vram-report.json \
  --output dist/softgpu-vram-evidence.json
~~~

The optional OPL example at examples/softgpu/inspect_vram_report.opl independently inspects a checked-in fixture in read-only mode. Replace the fixture with a report emitted by the running Pytyliki library before treating it as host evidence:

~~~sh
python -m oplague.lang check examples/softgpu/inspect_vram_report.opl
python -m oplague.lang run examples/softgpu/inspect_vram_report.opl --output dist/softgpu-vram-opl-report.json
~~~

A SHA-256 digest detects byte changes; it is not a digital signature or source attestation. The evidence proves only that the supplied report conforms to the accounting contract. It does not prove that system memory is pinned, will remain resident, or is physically dedicated to a GPU.
