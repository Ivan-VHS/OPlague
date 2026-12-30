# OPlague — Evidence-First Workbench Experience v1

**Status:** experience specification / proposed UI behavior.  
**Scope:** Windows device inventory, driver/package inspection, evidence review and separately authorized lifecycle operations.  
**Revision:** 2026-12-28.  
**Authority:** extends the existing OPlague architecture, Device Evidence Workbench and registered Imperial Blue product theme. It does not grant host permissions or change the read-only default.

## 1. Product translation

The Noir Player principles become an **evidence-first inspection surface**. OPlague is not a generic system dashboard and must not imitate a video player's controls. The primary object is the selected device or package; every secondary view must explain its evidence, uncertainty and permitted next step.

The workbench should feel compact because irrelevant actions are absent, not because important evidence is hidden behind unexplained icons.

## 2. Workspace anatomy

| Region | Responsibility | Visibility rule |
|---|---|---|
| Device inventory | Device identity, status, class and source | Primary list; searchable and keyboard navigable |
| Evidence inspector | Hardware IDs, provider, version, catalog/signature and OS-build context | Opens for the selected record |
| Evidence history | Snapshot time, source, provenance and freshness | Visible when evidence is stale, incomplete or compared |
| Plan preview | Exact target, proposed operation, prerequisites and recovery notes | Hidden for read-only browsing; shown before any permitted change |
| Activity rail | Scan progress, validation and audit events | Compact; expands when an operation needs attention |
| Details drawer | Raw metadata and technical diagnostics | On demand; never displaces the selected target identity |

Keep the selected device identity pinned while the user moves between metadata, signatures and compatibility evidence.

## 3. Contextual behavior

- **Inventory browsing:** prioritize identity, state, class and evidence freshness. Do not surface mutation buttons as the default action.
- **Package selection:** display file identity, catalog, signature metadata, publisher claims and hashes as separate facts.
- **Hardware-ID comparison:** show exact matches and candidate relationships with the source and matching rule. A candidate is not a compatibility verdict.
- **Stale or incomplete evidence:** move the relevant evidence field to the top of the inspector and state what is missing.
- **Plan review:** show a before/after summary, exact device, package, operation, elevation requirement, expiry, recovery boundary and confirmation phrase.
- **Authorized transaction:** expose only the dedicated lifecycle transaction path. Show each phase and the verified post-state; do not offer arbitrary shell or package execution.
- **Recovery review:** show the captured baseline and the evidence actually compared. Do not imply atomic rollback where the platform cannot guarantee it.

## 4. Evidence vocabulary

| State | Meaning |
|---|---|
| **Observed** | Returned by a named local inspection source |
| **Candidate match** | A matching rule found a possible relationship |
| **Verified metadata** | The selected metadata checks passed |
| **Stale** | Evidence is older than the declared freshness window |
| **Incomplete** | One or more required fields or sources are missing |
| **Unknown** | The source did not establish the fact |
| **Plan ready** | A bounded plan passed local validation; no system change occurred |
| **Awaiting confirmation** | The exact operation is awaiting user authorization |
| **Applied** | The dedicated transaction path reports the operation completed |
| **Post-state verified** | Independent post-operation checks match the expected state |
| **Recovery required** | The operation did not reach its expected state and needs review |

Never collapse “Observed”, “Candidate match” and “Verified metadata” into a generic green “Compatible” badge.

## 5. Visual language

- Preserve OPlague's registered **Imperial Blue** identity. The Noir Player gold accent is a source of hierarchy principles, not a replacement palette.
- Keep neutral surfaces for metadata and evidence tables; use the local semantic severity tokens for risk and warnings.
- Give signatures, hashes, hardware IDs and version strings a monospaced data style with copy affordances.
- Pair every state color with a text label and icon/shape.
- Use stable alignment for version numbers, device IDs and timestamps.
- Use restrained elevation for the inspector and plan preview; avoid decorative glow around security-sensitive controls.

## 6. Safety and interaction contract

- Inventory and evidence inspection remain read-only by default.
- A metadata match never grants permission to stage, install, remove or replace a driver.
- A mutation control appears only when the dedicated device-management path reports it is available for the exact selected target.
- A permitted operation must show a fresh evidence snapshot, expiring plan, typed confirmation, already-elevated session requirement, allowlisted argument vector, post-state verification and audit record.
- If a prerequisite changes after review, invalidate the plan and ask for a fresh inspection.
- No “one-click fix”, “repair all” or silent installation shortcut.
- Unknown evidence remains unknown. A missing source is not a clean bill of health.

## 7. Microcopy

| Situation | Preferred text |
|---|---|
| Empty inventory | “No device records loaded. Run a read-only inventory scan.” |
| Candidate found | “Candidate match only — compatibility is not certified.” |
| Signature present | “Signature metadata found. Trust and compatibility require separate checks.” |
| Evidence stale | “Evidence is stale. Refresh the snapshot before planning a change.” |
| Read-only plan | “Inspection plan validated. Windows state has not changed.” |
| Confirmation | “Review the exact device and operation before authorizing.” |
| Operation complete | “Operation reported complete. Post-state verification is still required.” |
| Unknown | “Unknown — the available source does not establish this fact.” |

## 8. Acceptance checklist

- [ ] The selected device/package remains visible across inspector sections.
- [ ] Read-only inspection is visually and behaviorally distinct from authorized change.
- [ ] Evidence source, timestamp and freshness are visible.
- [ ] Candidate matching is never presented as compatibility certification.
- [ ] Plan preview names the exact target, effect, prerequisite and recovery boundary.
- [ ] Stale or changed evidence invalidates the previous plan.
- [ ] Keyboard focus, text contrast, high-DPI layout and reduced motion are verified.
- [ ] Screenshots cover inventory, evidence details, stale evidence, plan preview and denied action.
- [ ] UI maturity claims are backed by the underlying implementation and tests.

**Implementation rule:** this specification does not authorize driver writes. Existing OPlague transaction architecture and safety controls remain authoritative.
