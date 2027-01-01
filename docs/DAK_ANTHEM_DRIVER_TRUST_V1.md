# DAK Anthem — Driver and Device Package Trust Contract v1

**Owner:** OPlague owns device/driver inventory, package evidence inspection and trust-boundary decisions. DAK owns the OS loader and permission model. This contract does not grant OPlague authority to install drivers or alter device firmware.

Mobile images may contain kernel modules, firmware blobs, hardware abstraction services and privileged device packages. Every component must be traceable to an exact DAK device profile and OS ABI revision. A matching product name or vendor string is not sufficient evidence.

## Required inspection

1. Hash the package and every listed payload before parsing metadata.
2. Verify the detached signature against an approved publisher identity and explicit trust policy.
3. Check package origin, build/source revision, declared ABI, architecture and exact target profile.
4. Inspect requested capabilities, device nodes, filesystem/network access and privileged service dependencies.
5. Reject unsigned, tampered, ambiguous, revoked or profile-mismatched packages.
6. Keep inventory, signature integrity, publisher trust, ABI compatibility and target compatibility as separate verdicts.

No wildcard model support, unsigned fallback, mutable path after hashing, implicit privilege escalation or radio/modem firmware writes. A valid signature does not prove driver correctness or hardware compatibility. A compatible ABI does not prove publisher trust.

The output is evidence for a DAK admission decision, not an installation command or an endorsement of every capability requested by a package.
