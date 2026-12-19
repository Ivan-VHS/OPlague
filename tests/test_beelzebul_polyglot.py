from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from security.beelzebul.polyglot import (
    MODULES, MODULE_PACK, ScanLimits, module_catalog, scan_repository,
)


class BeelzebulPolyglotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, relative: str, value: str | bytes) -> Path:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(value, bytes):
            target.write_bytes(value)
        else:
            target.write_text(value, encoding="utf-8")
        return target

    def test_catalog_has_exactly_33_unique_modules(self) -> None:
        catalog = module_catalog()
        self.assertEqual(len(MODULES), 33)
        self.assertEqual(len(catalog), 33)
        self.assertEqual([item["id"] for item in catalog],
                         [f"BZ-{number:03d}" for number in range(1, 34)])
        self.assertEqual(MODULE_PACK, "BEELZEBUL-POLYGLOT-33")

    def test_detects_eicar_across_stream_chunk_boundary(self) -> None:
        marker = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
        self.write("sample.com", b"A" * (64 * 1024 - 7) + marker)
        report = scan_repository(self.root)
        self.assertIn("BZ-005", {item.module_id for item in report.findings})

    def test_secret_is_redacted_from_report(self) -> None:
        secret = "super-secret-value-123456"
        self.write("src/config.py", f'API_TOKEN = "{secret}"\n')
        payload = json.dumps(scan_repository(self.root).to_dict())
        self.assertIn("BZ-008", payload)
        self.assertNotIn(secret, payload)

    def test_detects_java_process_and_deserialization_modules(self) -> None:
        self.write("src/Unsafe.java", """
            Runtime.getRuntime().exec(command);
            ObjectInputStream input = new ObjectInputStream(stream);
            input.readObject();
        """)
        ids = {item.module_id for item in scan_repository(self.root).findings}
        self.assertIn("BZ-018", ids)
        self.assertIn("BZ-019", ids)

    def test_detects_csharp_process_and_serialization_modules(self) -> None:
        self.write("src/Unsafe.cs", """
            Process.Start(userInput);
            var formatter = new BinaryFormatter();
        """)
        ids = {item.module_id for item in scan_repository(self.root).findings}
        self.assertIn("BZ-020", ids)
        self.assertIn("BZ-021", ids)

    def test_detects_reaper_oplague_and_pytyliki_sources(self) -> None:
        self.write("src/risk.rpr", 'make result := eval("untrusted")\n')
        self.write("src/policy.oplag", "policy allow_network true\n")
        self.write("src/ffi.c", "void run(char *value) { strcpy(buffer, value); }\n")
        ids = {item.module_id for item in scan_repository(self.root).findings}
        self.assertIn("BZ-022", ids)
        self.assertIn("BZ-023", ids)
        self.assertIn("BZ-024", ids)

    def test_detects_native_unsafe_api(self) -> None:
        self.write("src/buffer.c", "void f(char *p) { gets(p); }\n")
        self.assertIn("BZ-017", {item.module_id for item in scan_repository(self.root).findings})

    def test_detects_unicode_and_merge_markers(self) -> None:
        self.write("src/hidden.py", "name = 'safe'\u202e\n<<<<<<< HEAD\n")
        ids = {item.module_id for item in scan_repository(self.root).findings}
        self.assertIn("BZ-010", ids)
        self.assertIn("BZ-012", ids)

    def test_detects_workflow_and_docker_risks(self) -> None:
        self.write(".github/workflows/unsafe.yml", """
on:
  pull_request_target:
permissions:
  write-all: true
jobs:
  build:
    steps:
      - uses: actions/checkout@v4
""")
        self.write("Dockerfile", "FROM ubuntu:latest\n")
        ids = {item.module_id for item in scan_repository(self.root).findings}
        self.assertIn("BZ-025", ids)
        self.assertIn("BZ-026", ids)
        self.assertIn("BZ-029", ids)

    def test_missing_package_lock_is_reported(self) -> None:
        self.write("package.json", '{"name":"fixture","version":"1.0.0"}\n')
        self.assertIn("BZ-028", {item.module_id for item in scan_repository(self.root).findings})

    def test_budget_skips_oversized_file(self) -> None:
        self.write("large.txt", b"x" * 129)
        report = scan_repository(self.root, limits=ScanLimits(max_file_bytes=128, max_total_bytes=512))
        self.assertEqual(report.files_skipped, 1)
        self.assertEqual(report.files_scanned, 0)

    def test_symlink_root_is_rejected(self) -> None:
        link = self.root.parent / (self.root.name + "-link")
        try:
            link.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable on this platform")
        try:
            with self.assertRaises(ValueError):
                scan_repository(link)
        finally:
            link.unlink(missing_ok=True)

    def test_scan_is_read_only(self) -> None:
        path = self.write("src/plain.py", "def add(a, b): return a + b\n")
        before = path.read_bytes()
        scan_repository(self.root)
        self.assertEqual(path.read_bytes(), before)

    def test_four_independent_signals_add_concentration_finding(self) -> None:
        self.write("src/risky.py", """
            API_TOKEN = "super-secret-value-123456"
            eval(user_input)
            pickle.loads(payload)
            requests.get(url, verify=False)
            hashlib.md5(value)
        """)
        ids = {item.module_id for item in scan_repository(self.root).findings}
        self.assertIn("BZ-032", ids)


if __name__ == "__main__":
    unittest.main()
