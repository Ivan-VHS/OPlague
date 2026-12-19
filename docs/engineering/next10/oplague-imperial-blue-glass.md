# NEXT-10 — OPlague Imperial Blue / Glass adaptation

**Scope:** apply the user-selected five-color OPlague palette and the useful, performance-safe parts of Imperial Noir & Glass.  
**Primary workstream:** Domain & Integration Engineering (OPlague).  
**Baseline:** main, 2026-12-19.  
**Known:** Tk is the primary launcher; Tk has a Windows-only top-level Mica request and opaque fallback. The compiled Slint source is apps/desktop/ui/app.slint. The site is site/index.html.  
**Inferred:** the five-color product palette should replace old OPlague theme tokens on these three surfaces.  
**Unknown:** actual Windows Mica appearance, 200% scaling, assistive-technology behavior and cross-platform visual equivalence have not been requalified in this task.

| # | Stage / outcome | Dependency and acceptance gate | Risk / contingency | Confidence | Status |
|---:|---|---|---|---|---|
| 1 | Reconcile repository instructions, actual UI entry points and current design work | Read AGENTS, architecture, theme, build source, tests and open visual PR scope | Parallel design branches may be stale; start from current main | High | Verified |
| 2 | Define palette roles, contrast rules and bounded material hierarchy | Product-local spec records all five exact values and safe text/boundary pairs | Red/Cerulean cannot be general text colors; reserve for non-text signals | High | Verified |
| 3 | Adapt Tk semantic tokens without breaking saved settings | Existing theme tests retain DAK key and legacy aliases; all text pairs pass 4.5:1 | Preserve legacy token/API shape; use aliases where required | High | In progress |
| 4 | Add regression tests for palette roles, material fallback and status semantics | Run Python theme tests and full Python discovery | Tk display may be unavailable; test pure token logic headlessly | High | Ready |
| 5 | Adapt the actually compiled Slint desktop UI | cargo build -p oplague-desktop compiles the updated nested Slint file | Keep the root ui/app.slint legacy copy untouched | High | Ready |
| 6 | Apply progressive glass to the public site | Preserve all copy, links and narrow layout; add solid fallback for unavailable blur | Transparency can reduce contrast; keep content surfaces close to opaque | High | Ready |
| 7 | Align hero art, application catalogue and documentation | SVG uses only approved palette roles; catalogue accent matches product | Do not recolor app screenshots or global 22-color data | High | Ready |
| 8 | Run Python and Rust validation | Python discovery; Cargo fmt, tests, Clippy and Slint build | Toolchain/network/platform gaps must be stated, not waived | Medium | Predicted |
| 9 | Review accessibility and platform boundaries | Keyboard focus, status labels, reduced motion, 100–200% scaling; check links and diff | Windows Mica and screen-reader review require target machine | Medium | Predicted |
| 10 | Seal a reviewable PR and refresh the next horizon | PR shows focused diff, exact check outcomes and manual gaps | CI/permissions may block merge; keep PR unmerged | High | Predicted |

## Change rationale

This is an additive product adaptation, not a wholesale adoption of the uploaded monochrome/yellow palette. The user's five OPlague colors remain authoritative here. Glass is confined to shell chrome and web layers where it can be progressively enhanced. Dense inspection data stays opaque. No driver, device, package, inventory or evidence behavior is in scope.
