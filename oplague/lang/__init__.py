"""OPL — OPlague's versioned declarative inspection language."""
from __future__ import annotations

from .compiler import compile_program
from .diagnostics import OplDiagnostic, SourceSpan
from .parser import parse
from .runtime import compile_file, run_file


def compile_source(source: str):
    """Compile OPL source into the immutable, typed OPL IR."""
    return compile_program(parse(source))


__all__ = [
    "OplDiagnostic",
    "SourceSpan",
    "compile_file",
    "compile_source",
    "compile_program",
    "parse",
    "run_file",
]
