# QCS contour syntax

| Layer | Contract |
|---|---|
| Lexing | bounded UTF-8 tokens and source positions |
| Parsing | contour metadata and handoff markers |
| Validation | schema, domain and frame checks |
| Output | explicit diagnostics and JSON |
| Excluded | compiler, firmware or hardware control |

Run `python -m tools.qcs dialects` and `python -m tools.qcs validate file.qcs`. A passing syntax check does not validate a driver or device.


## ASCII-first source syntax

QCS source syntax is restricted to ASCII keywords, identifiers and operators. Identifiers use [A-Za-z_][A-Za-z0-9_]*. Use ordinary ASCII separators, parentheses, brackets and comparison operators. Do not require Greek letters, mathematical glyphs, typographic arrows, Unicode subscripts, combining marks, emoji or decorative sigils in source files.

UTF-8 remains permitted in quoted text, comments and documentation. Any UI may render formulas, symbols and localized labels, but the canonical source representation must be directly enterable from a phone keyboard without a symbol palette.

The same rule applies to first-party custom language and configuration DSLs in this repository. Standard C, C++, Rust, Python and other implementation languages retain their normal language grammars.
