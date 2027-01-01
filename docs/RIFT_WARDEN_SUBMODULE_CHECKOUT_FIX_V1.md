# OPlague checkout integrity — Reaper submodule

The repository tree contains a gitlink at `src/ecosystem/Reaper` pointing to commit `feb5293fcedcd3c987ce2ec32b7ffb8259902f6e`, which resolves in `Ivan-VHS/Reaper`. The root `.gitmodules` file was absent, causing `actions/checkout` cleanup to fail with “No url found for submodule path”.

The restored mapping points that path to the canonical `https://github.com/Ivan-VHS/Reaper.git` remote. It does not move the gitlink, update the pinned submodule commit, or introduce a second source tree. This repairs checkout metadata only; it does not certify the OPlague security scan or asset signatures.