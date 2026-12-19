# Beelzebul Polyglot Module Pack 33

This pack is a bounded, read-only extension to the existing Beelzebul 66-rule
repository policy. It does not replace, renumber, suppress or reinterpret the
canonical 66 rules.

## The 33 modules

| Range | Modules |
|---|---|
| BZ-001–007 | Path boundary, resource budget, streaming SHA-256, local signature matching, EICAR test marker, binary-format mismatch, read-only inspection |
| BZ-008–016 | Credential literals, private-key material, bidirectional controls, zero-width characters, merge markers, dynamic execution, unsafe deserialization, TLS bypass, weak digests |
| BZ-017–024 | C/C++ unsafe API, Java process launch, Java serialization, C# process launch, C# serialization, Reaper dynamic host effects, OPlague policy escalation, Pytyliki native FFI boundary |
| BZ-025–030 | Privileged GitHub workflow triggers, unpinned Actions, floating dependency versions, missing lockfiles, floating container bases, unverified remote downloads |
| BZ-031–033 | Input-to-sink correlation, multi-signal concentration, exception/report governance |

## Operating boundaries

The scanner never executes candidate code, installs dependencies, contacts remote
feeds, deletes files, moves files to quarantine, or modifies the inspected tree.
SHA-256 indicators must be supplied locally by the caller. Archive entries are
not extracted. Files, depth, bytes and findings are bounded. Symlinks are skipped,
and a symlink scan root is rejected.

A static match is a lead for review, not proof of malware. In particular,
process-launch, serialization and weak-crypto findings need context before a
security decision is made. Reports contain rule IDs and redacted summaries, not
matched secret values or source excerpts.

## CLI

~~~sh
python3 tools/beelzebul_polyglot.py . --strict
python3 tools/beelzebul_polyglot.py . --output beelzebul-polyglot-report.json
~~~

The existing 66-rule scanner and its separate CI gate remain authoritative for
the original policy. This pack is additive and independently regression-tested.
