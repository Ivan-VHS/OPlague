"""Compatibility entry point for the correctly named OPlague application."""

from oplague.inspection import inspect_package, parse_inf_text
from oplage_app import list_pnp_devices, main

if __name__ == "__main__":
    raise SystemExit(main())
