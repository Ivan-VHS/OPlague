PYTHON ?= python3
CARGO ?= cargo

.PHONY: check test python-check rust-check

# Verify both supported desktop surfaces in one repository-owned entry point.
check: python-check rust-check

test: check

python-check:
	$(PYTHON) tools/native_surface_gate.py
	$(PYTHON) control-center/validate.py
	$(PYTHON) -m oplague.lang web-check examples/web/hello.opl
	$(PYTHON) -m compileall -q oplague_app.py oplage_app.py control-center tools tests
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m oplague --verify
	$(PYTHON) -m oplague --catalog

rust-check:
	$(CARGO) fmt --all -- --check
	$(CARGO) test --workspace
	$(CARGO) clippy --workspace --all-targets -- -D warnings
	$(CARGO) build -p oplague-desktop
