# Rift Warden asset trust boundary — OPlague

OPlague contributes an evidence envelope for a future Rift Warden asset package. The record binds game/package identity, format, bounded size, payload digest, publisher, signature status, exact target profile and read-only policy.

The Reaper module only validates the metadata shape and refuses unverified/revoked/unknown signatures. Cryptographic verification, publisher trust-chain evaluation, package scanning and installation remain with trusted package/security providers. This commit does not sign or install any asset package.