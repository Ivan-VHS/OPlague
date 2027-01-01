# CROWN//FOUR content privacy boundary

CROWN//FOUR ships Kairo as a synthetic fictional game character, not as a
photographic transformation of a person. The package must not contain the
source photographs, face crops, biometric templates, private social content,
personal name/handle, tattoo or jewelry markers, or private metadata.

EXIF and XMP are stripped. Paths are relative; symlinks, executable assets,
remote assets, network runtime, telemetry and dynamic code loading are denied.
The v1 JSON policy is the canonical fail-closed boundary. The regression suite
checks the policy defaults on every relevant change.
