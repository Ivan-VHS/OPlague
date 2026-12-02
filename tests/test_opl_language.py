from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from oplague.lang import compile_source
from oplague.lang.cli import main
from oplague.lang.diagnostics import OplDiagnostic
from oplague.lang.lexer import tokenize
from oplague.lang.parser import parse
from oplague.lang.runtime import run_file


def write_program(root: Path, source: str) -> Path:
    path = root / "audit.opl"
    path.write_text(source, encoding="utf-8")
    return path


def config_program(path: str = "settings.json", predicate: str = 'settings.format == "json"') -> str:
    return f'''oplague 1;
workspace "test" {{
    root ".";
    max_files 4;
    max_file_bytes 1048576;
}}
inspect config "{path}" as settings;
require {predicate};
report json;
'''


class OplLexerTests(unittest.TestCase):
    def test_tokenizes_keywords_strings_numbers_comments_and_end(self) -> None:
        tokens = tokenize('oplague 1; # comment\ninspect dll "a.dll" as image;')
        kinds = [token.kind for token in tokens]
        self.assertEqual(kinds[:5], ["OPLAGUE", "INTEGER", "SEMICOLON", "INSPECT", "DLL"])
        self.assertEqual(kinds[-1], "EOF")
        self.assertEqual(next(token.value for token in tokens if token.kind == "STRING"), "a.dll")

    def test_rejects_unterminated_string(self) -> None:
        with self.assertRaisesRegex(OplDiagnostic, "unterminated string"):
            tokenize('oplague 1; inspect dll "broken')

    def test_rejects_invalid_escape(self) -> None:
        with self.assertRaises(OplDiagnostic):
            tokenize(r'oplague 1; inspect dll "\q" as image;')

    def test_rejects_oversized_source(self) -> None:
        with self.assertRaisesRegex(OplDiagnostic, "source exceeds"):
            tokenize(" " * (1024 * 1024 + 1))


class OplParserTests(unittest.TestCase):
    def test_parses_complete_v1_program(self) -> None:
        program = parse(config_program())
        self.assertEqual(program.version, 1)
        self.assertEqual(program.workspace.max_files, 4)
        self.assertEqual(len(program.statements), 3)

    def test_parses_boolean_precedence(self) -> None:
        program = parse('oplague 1; require true or false and not false;')
        self.assertEqual(len(program.statements), 1)

    def test_rejects_unsupported_language_version(self) -> None:
        with self.assertRaisesRegex(OplDiagnostic, "unsupported OPL version"):
            parse("oplague 2;")

    def test_rejects_duplicate_workspace_keys(self) -> None:
        source = 'oplague 1; workspace "x" { root "."; root "other"; }'
        with self.assertRaisesRegex(OplDiagnostic, "duplicate workspace key"):
            parse(source)

    def test_rejects_unknown_declaration(self) -> None:
        with self.assertRaises(OplDiagnostic):
            parse("oplague 1; execute 'something';")


class OplCompilerTests(unittest.TestCase):
    def test_lowers_source_to_versioned_typed_ir(self) -> None:
        ir = compile_source(config_program())
        self.assertEqual(ir.version, 1)
        self.assertEqual(ir.instructions[0].kind, "config")
        self.assertEqual(ir.instructions[1].expression.value_type, "bool")

    def test_rejects_unknown_alias(self) -> None:
        with self.assertRaisesRegex(OplDiagnostic, "unknown artifact alias"):
            compile_source('oplague 1; require missing.format == "json";')

    def test_rejects_unknown_field_for_artifact_kind(self) -> None:
        source = 'oplague 1; inspect config "x.json" as settings; require settings.is_dll == true;'
        with self.assertRaisesRegex(OplDiagnostic, "unknown field"):
            compile_source(source)

    def test_rejects_non_boolean_requirement(self) -> None:
        with self.assertRaisesRegex(OplDiagnostic, "require expression must be boolean"):
            compile_source('oplague 1; require 42;')

    def test_rejects_duplicate_alias(self) -> None:
        source = 'oplague 1; inspect config "a.json" as item; inspect config "b.json" as item;'
        with self.assertRaisesRegex(OplDiagnostic, "duplicate artifact alias"):
            compile_source(source)

    def test_dll_import_exports_are_typed_string_arrays(self) -> None:
        source = 'oplague 1; inspect dll "native.dll" as native; require "kernel32.dll!CreateFileW" in native.imports;'
        ir = compile_source(source)
        self.assertEqual(ir.instructions[1].expression.value_type, "bool")


class OplRuntimeTests(unittest.TestCase):
    def test_runs_json_config_and_emits_workspace_relative_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "settings.json").write_text('{"graphics":{"quality":"high"},"enabled":true}', encoding="utf-8")
            program = write_program(root, config_program())
            report = run_file(program)
        self.assertEqual(report["schema"], "oplague.opl-report.v1")
        self.assertEqual(report["result"], "passed")
        self.assertEqual(report["artifacts"][0]["path"], "settings.json")
        self.assertEqual(report["artifacts"][0]["format"], "json")
        self.assertEqual(report["summary"]["checks_passed"], 1)

    def test_fails_when_requirement_is_false(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "settings.json").write_text('{"enabled":true}', encoding="utf-8")
            program = write_program(root, config_program(predicate="settings.value_count > 20"))
            with self.assertRaisesRegex(OplDiagnostic, "requirement failed"):
                run_file(program)

    def test_rejects_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root.parent / "outside.json"
            outside.write_text("{}", encoding="utf-8")
            program = write_program(root, config_program(path="../outside.json"))
            with self.assertRaisesRegex(OplDiagnostic, "unsafe artifact path"):
                run_file(program)
            outside.unlink()

    def test_rejects_duplicate_json_keys(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "settings.json").write_text('{"a":1,"a":2}', encoding="utf-8")
            program = write_program(root, config_program())
            with self.assertRaisesRegex(OplDiagnostic, "duplicate JSON key"):
                run_file(program)

    def test_rejects_nested_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root.parent / "outside-opl.json"
            outside.write_text("{}", encoding="utf-8")
            (root / "nested").mkdir()
            try:
                (root / "nested" / "link.json").symlink_to(outside)
            except (OSError, NotImplementedError):
                outside.unlink()
                self.skipTest("symbolic links are unavailable")
            program = write_program(root, config_program(path="nested/link.json"))
            try:
                with self.assertRaisesRegex(OplDiagnostic, "symbolic links"):
                    run_file(program)
            finally:
                outside.unlink()

    def test_cli_check_does_not_open_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            program = write_program(root, config_program(path="missing.json"))
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = main(["check", str(program)])
        self.assertEqual(status, 0)
        self.assertIn("OPL VALID", output.getvalue())

    def test_cli_run_writes_only_explicit_report_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "settings.json").write_text('{"enabled":true}', encoding="utf-8")
            program = write_program(root, config_program())
            report_path = root / "report.json"
            with contextlib.redirect_stdout(io.StringIO()):
                status = main(["run", str(program), "--output", str(report_path)])
            report = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(status, 0)
        self.assertEqual(report["result"], "passed")


if __name__ == "__main__":
    unittest.main()
