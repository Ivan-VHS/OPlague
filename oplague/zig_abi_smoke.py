import ctypes
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
libdir = root / "zig" / "zig-out" / "lib"
if sys.platform == "win32":
    library_path = libdir / "ivhs_oplague_zig.dll"
elif sys.platform == "darwin":
    library_path = libdir / "libivhs_oplague_zig.dylib"
else:
    library_path = libdir / "libivhs_oplague_zig.so"
if not library_path.exists():
    raise SystemExit(f"Zig shared library was not built: {library_path}")

library = ctypes.CDLL(str(library_path))
library.ivhs_oplague_zig_abi_version.argtypes = []
library.ivhs_oplague_zig_abi_version.restype = ctypes.c_uint32
library.ivhs_oplague_validate_scan_window.argtypes = [
    ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64, ctypes.POINTER(ctypes.c_uint64)
]
library.ivhs_oplague_validate_scan_window.restype = ctypes.c_uint8

assert library.ivhs_oplague_zig_abi_version() == 1
end = ctypes.c_uint64()
assert library.ivhs_oplague_validate_scan_window(100, 50, 200, ctypes.byref(end)) == 0
assert end.value == 150
assert library.ivhs_oplague_validate_scan_window(199, 2, 200, ctypes.byref(end)) == 2
print("OPlague Zig ctypes ABI: OK")
