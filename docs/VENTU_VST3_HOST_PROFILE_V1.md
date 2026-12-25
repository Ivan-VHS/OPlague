# VentuSample VST3 host profile in OPLAG

The OPLAG example validates a static profile for the optional VST3 effect host in VentuSample. It records the current implementation boundary and the native-code trust model.

OPLAG performs static declaration parsing and manifest validation only. It does not scan VST3 folders, load DLL/SO code, install plug-ins, execute plug-ins, or provide a sandbox. The host profile therefore records VentuSample's existing behavior rather than implying that OPLAG is a plug-in loader.

VentuSample's host is optional and requires a Steinberg VST3 SDK installed locally at build time. User-selected effect modules execute native code in the VentuSample process. Use trusted publishers and locations; this is not process isolation.

The profile is intentionally candid about the current gaps: VST3 instruments/MIDI events, multi-bus and sidechain routing, vendor editors, persistent plug-in state and automatic delay compensation are not yet implemented.
