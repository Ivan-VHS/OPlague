# Human Agency — OPlague Read-only Review Adapter

The standalone Rust crate in `agency/` adds a reversible review workspace around OPlague's existing evidence-first, read-only model.

## Implemented

- Versioned findings, history, restore and stale-safe preview.
- Open line-oriented export with UTF-8 hex fields.
- Deterministic collaboration register and evidence-ranked explanations.
- Adaptive access profile, attention budget, inspectable privacy receipts and scoped expiring context.
- Explicitly confirmed irreversible proposals and a read-only extension allowlist.

## Verify

```sh
cargo test --manifest-path agency/Cargo.toml
```

## Boundaries

This is a host-side review component. It does not install, load, enable, remove or modify drivers; it does not execute imported package payloads. The export is for interchange, not a signature. The extension allowlist rejects driver-write operations; it is not an operating-system sandbox.
