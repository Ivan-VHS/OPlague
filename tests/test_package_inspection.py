from __future__ import annotations

import stat
from pathlib import Path
import tempfile
import unittest
import zipfile

from oplague.inspection import inspect_package


class PackageInspectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def make_zip(self, name: str, members: list[tuple[str, bytes]]) -> Path:
        path = self.root / name
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for member_name, payload in members:
                archive.writestr(member_name, payload)
        return path

    def test_inspects_inf_and_catalog_without_extracting_members(self) -> None:
        inf = (
            b"[Version]\nProvider=Example Vendor\nClass=Net\n"
            b"DriverVer=01/01/2026,1.0.0.0\n"
        )
        path = self.make_zip("driver.zip", [
            ("driver.inf", inf),
            ("driver.cat", b"catalog placeholder"),
            ("payload.bin", b"not executed"),
        ])
        report = inspect_package(path)
        self.assertEqual(report["format"], "ZIP")
        self.assertEqual(report["entry_count"], 3)
        self.assertEqual(report["inf_files"][0]["metadata"]["provider"], "Example Vendor")
        self.assertEqual(report["catalog_files"], ["driver.cat"])
        self.assertEqual(report["archive_security"]["disposition"], "no_metadata_flags")
        self.assertTrue(report["archive_security"]["metadata_only"])
        self.assertIn("not extracted or executed", report["inspection"])

    def test_duplicate_casefolded_paths_are_reported_and_not_double_counted(self) -> None:
        path = self.make_zip("duplicate.zip", [
            ("Driver.inf", b"[Version]\nProvider=First\n"),
            ("driver.INF", b"[Version]\nProvider=Second\n"),
        ])
        report = inspect_package(path)
        self.assertEqual(len(report["inf_files"]), 1)
        self.assertEqual(report["archive_security"]["duplicate_paths"], ["driver.INF"])
        self.assertEqual(report["archive_security"]["disposition"], "manual_review")

    def test_traversal_and_absolute_member_paths_are_rejected(self) -> None:
        for name in ("../escape.inf", "/absolute.inf", "C:/drive.inf", "folder/../../escape.inf"):
            with self.subTest(name=name):
                path = self.make_zip("unsafe.zip", [(name, b"payload")])
                with self.assertRaisesRegex(ValueError, "Unsafe archive path"):
                    inspect_package(path)

    def test_windows_device_names_and_stream_paths_are_rejected(self) -> None:
        unsafe_names = (
            "NUL.txt",
            "folder/CON.inf",
            "folder/COM1.cat",
            "folder/LPT9.sys",
            "folder/payload:stream.inf",
            "folder/trailing./driver.inf",
            "folder/trailing /driver.inf",
            "folder/bad?.inf",
        )
        for name in unsafe_names:
            with self.subTest(name=name):
                path = self.make_zip("unportable.zip", [(name, b"payload")])
                with self.assertRaisesRegex(ValueError, "Unsafe archive path"):
                    inspect_package(path)

    def test_symlink_members_are_flagged_but_never_read(self) -> None:
        path = self.root / "symlink.zip"
        info = zipfile.ZipInfo("linked.inf")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr(info, b"../outside.inf")
        report = inspect_package(path)
        self.assertEqual(report["inf_files"], [])
        self.assertEqual(report["archive_security"]["symbolic_links"], ["linked.inf"])
        self.assertEqual(report["archive_security"]["disposition"], "manual_review")

    def test_extreme_compression_ratio_is_rejected(self) -> None:
        path = self.make_zip("ratio.zip", [("payload.bin", b"A" * 2_000_000)])
        with self.assertRaisesRegex(ValueError, "compression ratio"):
            inspect_package(path)

    def test_non_zip_payload_is_rejected(self) -> None:
        path = self.root / "driver.exe"
        path.write_bytes(b"not an inspectable package")
        with self.assertRaisesRegex(ValueError, "Supported package formats"):
            inspect_package(path)

    def test_symlink_package_path_is_rejected(self) -> None:
        target = self.make_zip("target.zip", [("driver.inf", b"[Version]\nProvider=Test\n")])
        link = self.root / "linked.zip"
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable on this platform")
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            inspect_package(link)


if __name__ == "__main__":
    unittest.main()
