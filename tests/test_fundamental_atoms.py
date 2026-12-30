from __future__ import annotations

import unittest

from oplag.atoms import FundamentalAtomError, get_atom, validate_atom_ids
from oplag.compiler import OplagError, build_manifest, parse_source


SOURCE = """oplag 1
project atom.catalog version "1.0.0" target "x86_64-test"
atom bitfield_mask
atom file_descriptor
"""


class FundamentalAtomsTests(unittest.TestCase):
    def test_registry_contains_136_stable_entries(self) -> None:
        self.assertEqual(get_atom("transistor").ordinal, 1)
        self.assertEqual(get_atom("futex_word").ordinal, 136)
        self.assertEqual(get_atom("bitfield_mask").domain, "binary_semantics")

    def test_unknown_and_duplicate_ids_are_rejected(self) -> None:
        with self.assertRaises(FundamentalAtomError):
            get_atom("not_an_atom")
        with self.assertRaises(FundamentalAtomError):
            validate_atom_ids(["bitfield_mask", "bitfield_mask"])

    def test_oplag_atom_declarations_are_compile_time_only(self) -> None:
        program = parse_source(SOURCE)
        self.assertEqual(program["atoms"], ["bitfield_mask", "file_descriptor"])
        manifest = build_manifest(SOURCE)
        self.assertEqual(manifest["fundamental_atoms"]["ids"], ["bitfield_mask", "file_descriptor"])
        self.assertEqual(manifest["fundamental_atoms"]["execution"], "catalog_only")
        self.assertFalse(manifest["execution"]["native_library_loaded"])
        self.assertFalse(manifest["execution"]["payload_executed"])

    def test_unknown_atom_statement_fails_with_stable_diagnostic(self) -> None:
        source = 'oplag 1\nproject demo version "1" target "x64-test"\natom missing_atom\n'
        with self.assertRaisesRegex(OplagError, "OPLAG-E0051"):
            parse_source(source)

    def test_duplicate_atom_statement_fails_with_stable_diagnostic(self) -> None:
        source = SOURCE + "atom bitfield_mask\n"
        with self.assertRaisesRegex(OplagError, "OPLAG-E0052"):
            parse_source(source)


if __name__ == "__main__":
    unittest.main()
