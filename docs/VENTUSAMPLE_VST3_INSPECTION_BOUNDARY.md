# OPlague / VentuSample VST3 inspection boundary

This integration is a versioned, read-only policy declaration. It does not add a VST3 scanner, load a DLL, instantiate a plug-in, or provide an operating-system sandbox.

OPlague owns static inspection policy and evidence disposition:
- malformed or untrusted inventory entries are rejected or quarantined;
- only declared metadata is inspected;
- driver installation, DLL loading, network access and execution remain denied by the OPLAG bundle.

VentuSample's current optional VST3 host is a separate product boundary. It can host explicitly selected, trusted mono/stereo Float32 audio effects in process. It does not yet claim VST3 instruments, sidechain/multi-bus layouts, native editor embedding, persistent plug-in state or automatic plug-in delay compensation. Since the current host executes native code in process, this inspection profile must not be described as plug-in sandboxing.

The profile is useful for a future preflight workflow: enumerate metadata without launching a plug-in, quarantine suspicious or malformed records, then require explicit human selection before the existing host is asked to load a trusted effect.

Validation:
- Parse the audit profile as JSON.
- Check it against the versioned JSON Schema.
- Confirm the OPLAG policy keeps DLL loading, network and driver installation disabled and static inspection only enabled.
