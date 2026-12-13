# Reaper backend: OPlague static inspection profile

**Owner:** Reaper owns backend language semantics and route/capability policy.  
**Consumer:** OPlague OPLAG v1, as an offline audit bundle.  
**Status:** static declarations only; not a server adapter.

## Purpose

The PHP-backend keyword inventory supplied for this work describes a broad family of server-side workloads: HTTP routing, REST and GraphQL, middleware, authentication, SQL and ORM, cache, queues, workers, files, webhooks, streaming, metrics, API schemas and deployment. Reaper is the canonical language and contract owner for general product/backend logic. OPlague must not become a second general-purpose web language: OPLAG remains a static resource and policy manifest.

The audit bundle at `examples/backend-audit.oplag` points to three versioned JSON snapshots:

- `examples/backend-audit/api.v1.json` — the existing local API routes and transport boundary;
- `examples/backend-audit/capabilities.v1.json` — host-issued authority names and default-deny policy;
- `examples/backend-audit/features.v1.json` — implemented, compatibility, contracted and specified feature maturity.

## Safe inspection

From the repository root:

```sh
python -m oplag check examples/backend-audit.oplag
python -m oplag check examples/backend-audit.oplag --root examples
```

The second command verifies that the declared files exist beneath the selected root. OPLAG does not open their contents as an executable program, start a listener, perform outbound requests, load native libraries, install drivers or execute payloads. Its policy deliberately fixes network, native loading and driver installation to `false`. The `python -m oplag` examples are the repository's current bootstrap validation entrypoint only; they are not a target runtime or a recommendation to add Python server logic. Reaper-owned CLI dispatch is a later migration gate and is not claimed as implemented here.

## Integration boundary

The native Reaper slice in `include/reaper/http_request.h` and `src/http_request.c` validates a bounded HTTP/1.1 request line without allocation. It is not a full HTTP parser, body decoder, router, socket server or OS sandbox. `backend/web.v1.rpr` owns the versioned route and feature inventory. The existing `reaper/backend.py` remains a loopback-only compatibility host until a separately tested native transport, authentication, storage and runtime path replaces each part.

Maturity labels are evidence labels, not aspirations: `native_c17` requires native source and regression coverage; `compatibility` identifies the existing Python host; `reaper_contract` identifies language-owned contracts; `specified` is not implemented; and `delegated` requires independent provider evidence. Do not promote a feature without positive, negative, boundary, replay and integration tests.
