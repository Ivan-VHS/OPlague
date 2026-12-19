from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from oplague.lang.runtime import compile_file, execute
from oplague.lang.diagnostics import OplDiagnostic


class OplBeelzebulSourceTests(unittest.TestCase):
    def test_typed_source_inspection_detects_java_risk(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "fixture.java").write_text(
                "class Fixture { void run(String input) { Runtime.getRuntime().exec(input); } }\n",
                encoding="utf-8",
            )
            program_path = root / "audit.opl"
            program_path.write_text(
                'oplague 1;\n'
                'workspace "fixture" { root "."; max_files 4; max_file_bytes 2097152; }\n'
                'policy "read only" { mode read_only; }\n'
                'inspect source "fixture.java" as candidate;\n'
                'require candidate.language == "java";\n'
                'require candidate.dynamic_execution == true;\n'
                'report json;\n',
                encoding="utf-8",
            )
            source_path, program = compile_file(program_path)
            report = execute(program, source_path)
            artifact = report["artifacts"][0]
            self.assertEqual(artifact["language"], "java")
            self.assertTrue(artifact["dynamic_execution"])
            self.assertTrue(artifact["process_execution"])
            self.assertIn("process_execution", artifact["security_signals"])

    def test_source_inspection_rejects_oversized_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "large.py").write_text("x" * (2 * 1024 * 1024 + 1), encoding="utf-8")
            program_path = root / "audit.opl"
            program_path.write_text(
                'oplague 1;\n'
                'workspace "fixture" { root "."; max_files 2; max_file_bytes 2097152; }\n'
                'policy "read only" { mode read_only; }\n'
                'inspect source "large.py" as candidate;\n'
                'report json;\n',
                encoding="utf-8",
            )
            source_path, program = compile_file(program_path)
            with self.assertRaisesRegex(OplDiagnostic, "OPL-E256"):
                execute(program, source_path)

    def test_source_inspection_does_not_modify_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "plain.py"
            content = "def safe(value): return value\n"
            source.write_text(content, encoding="utf-8")
            program_path = root / "audit.opl"
            program_path.write_text(
                'oplague 1;\ninspect source "plain.py" as candidate;\nreport json;\n',
                encoding="utf-8",
            )
            source_path, program = compile_file(program_path)
            execute(program, source_path)
            self.assertEqual(source.read_text(encoding="utf-8"), content)


if __name__ == "__main__":
    unittest.main()
