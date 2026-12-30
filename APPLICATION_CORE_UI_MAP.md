# OPlague — Application Core & UI Reachability Map

## Product boundary

**One product:** OPlague Device Workbench.  
**Canonical domain owner:** Rust workspace crates.  
**Native shell:** compiled Slint UI in `ui/app.slint`, hosted by the Rust desktop application.

The Rust crates own device inventory, matching, package analysis and operation policy. Slint is a presentation layer only.

## Application kernel

The application kernel owns startup, service/capability registration, scan jobs, cancellation, freshness tracking, policy checks, typed command dispatch, recovery state and evidence receipts. All views call the same Rust application facade.

## Module-to-UI map

| Module | Main UI destination | Required reachable actions |
|---|---|---|
| Device Graph | Inventory | Scan, filter, group and inspect normalized devices |
| Package Lens | Packages | Inspect package metadata, hashes, signatures and provenance |
| Match Desk | Compatibility | Review explainable hardware/package matches and uncertainty |
| Driver Plan | Driver Plans | Create and inspect versioned proposals and impact summaries |
| Policy Gate | Authorization | Inspect policy decisions, required scopes and blocked actions |
| Privilege Broker | Approved Operations | Show approved operations and request explicit authorization |
| Recovery | Recovery | Inspect pre-change state and available recovery plans |
| Evidence Receipt | Evidence | Export and verify scan, package and operation receipts |
| CLI/Desktop | Command Center | Reach the same Rust services and explain the result state |

## Reachability and safety contract

Every implemented Rust application service must have a Slint route and a UI/service test. A hidden internal service may remain non-user-facing only when it is explicitly infrastructure-only and referenced by a user-facing workflow. Read-only inspection is the default. A UI click is never authorization for a privileged host mutation.

All mutation flows require a visible proposal, bounded scope, explicit approval, timeout, recovery evidence and post-action verification. Stale or unknown device/package evidence fails closed.

## Native rules

Keep Slint compiled into the application. No browser/WebView or HTML/CSS/JavaScript runtime UI. Keep Python limited to validation, tests and evidence import—not a second production engine.

## Completion gate

Compare the Rust public service/command inventory with the Slint page/action registry. Require 100% reachability for implemented user-facing capabilities, keyboard navigation, text scaling, reduced-motion support, no-device/provider-unavailable states, and a clean Cargo workspace build.