# Potreby audio endpoint diagnostics v1

OPlague's role is limited to read-only device and driver evidence for
compatibility investigations. The current Potreby Linux host delegates
playback to `ffplay`; OPlague is not a runtime dependency and does not
participate in music selection.

## Safe diagnostic scope

A diagnostic report may record:

- operating-system version and architecture;
- detected audio endpoint identifiers and reported state;
- endpoint/driver provider and version when available;
- whether the default user-space route is present;
- whether the external player executable is discoverable;
- an explicit statement that no device or system configuration was changed.

## Prohibited actions

The Potreby soundtrack integration does not authorize driver installation,
device staging, registry edits, endpoint switching, privilege escalation,
kernel loading or network downloads. An endpoint inventory is evidence, not
proof of successful playback.

Audio failure must remain fail-silent and must not affect gameplay.