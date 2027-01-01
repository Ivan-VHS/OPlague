# Potreby voice-pack archive review

OPlague's contribution is the package-security boundary for an optional media archive. The review is about archive structure and file provenance; it does not decode audio or manage the host's audio devices.

## Fail-closed checks

- Verify the outer archive digest against a separately supplied value.
- Normalize each entry before checking its path; reject absolute paths, parent traversal, drive prefixes, UNC paths, symlinks and duplicate normalized names.
- Enforce compressed and expanded size limits before extraction.
- Permit only the documented manifest, checksum, notes and OGG phrase members.
- Verify every declared SHA-256 before the pack is copied into an application resource directory.
- Reject unlisted executable content and any archive entry that would overwrite an existing executable or configuration file.

## Potreby expectations

The reviewed pack contains 67 OGG clips in each of two pitch-profile directories. Every clip is 48 kHz, two-channel dual mono. The review must report the two facts independently: metadata inspection does not prove the two decoded channels are identical, and a matching file hash does not prove the archive is safe to extract.

No finding should classify a speaker's gender from the directory names; they identify pitch presets only.
