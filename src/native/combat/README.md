# OPlague Combat Geometry Adapter

C17, allocation-free AABB contact for the Potreby procedural arena.

- Strict rectangle overlap: edge-touch is not a hit.
- Empty boxes and coordinate overflow are rejected before arithmetic.
- Overlap dimensions are returned for impact telemetry and contact classification.

The adapter owns geometry only. Potreby remains authoritative for fighter plans, damage and round progression.

Build and test from the repository root:

~~~sh
cmake -S . -B build -DBUILD_TESTING=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~
