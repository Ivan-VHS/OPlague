# OPlague — search visibility, product growth and trust

**Scope:** search discovery, evidence quality, support reputation and accountable measurement. No ranking, conversion or revenue lift is claimed without data.

## Product positioning
A Windows device, driver and package inspection workbench for evidence-led lifecycle review. Its core workflows observe hardware and inspect package metadata without executing inspected payloads.

**Audience:** Windows administrators, hardware and driver engineers, support technicians and maintainers responsible for device inventories.

**Search intent:** inspect Plug and Play devices, understand driver metadata, review INF and ZIP package contents safely, and produce traceable inventory reports.

**Topic cluster:** Windows device inventory; driver package inspection; Plug and Play diagnostics; INF metadata review; read-only driver lifecycle.

**Accuracy guardrail:** Present OPlague as an inspection and evidence workbench. Do not imply automatic driver installation, removal, remediation, malware certification or guaranteed hardware compatibility.

## SEO and Google visibility
- Keep `README.md`, the getting-started guide, inspection documentation, release notes and `site/index.html` aligned on supported Windows versions, permissions, input limits and read-only behavior.
- Publish task-specific guides: inventory a host, interpret Plug and Play identifiers, inspect INF metadata, review bounded ZIP contents, export a report and understand unsupported packages.
- Every technical example must state prerequisites, privilege requirements, tested Windows version, input bounds, expected result and limitations.
- Use unique page titles/descriptions, semantic headings, one clear H1, descriptive internal links and meaningful alt text for genuine screenshots. Do not create pages that target near-identical keyword variants.
- Keep social previews aligned with page content. Add structured data only for visible product facts; do not invent security certification, compatibility guarantees, ratings or adoption numbers.
- Add canonical URLs and sitemap only once the public domain and deployed path are verified. Verify the property in Google Search Console before reporting index coverage.
- Measure impressions, clicks, CTR, queries and index coverage; rankings are not guaranteed.

## Search crawler boundaries
Public product guides and release notes may be indexed. Local inventory reports, internal workbenches, test fixtures, sample driver packages and any user/device-specific data must remain private. Use page-level `noindex` for accidentally hosted internal surfaces. A `robots.txt` disallow rule does not reliably remove a URL from results. Do not block rendering resources needed by public pages.

## AMP
AMP is not needed for the device-inspection product or its workbench. Keep instructions and demos on normal HTML. Consider AMP only for an independently useful editorial article with equivalent content/actions and a maintained canonical relationship; AMP itself is not a ranking boost.

## SERM and trust operations
Treat public issues, support requests, changelog entries and reproducible reports as the evidence base. For a driver/package issue, state the affected version, the package or hardware scope, the exact observation, safe workaround and linked correction. Separate user-submitted reports from verified findings. Do not claim a driver is safe or malicious based on an unverified scan; do not fabricate reviews.

## SMM and technical distribution
Demonstrate real read-only workflows with sanitized sample data: device inventory, metadata inspection, bounded archive review and report export. Publish a short walkthrough and link it to the matching guide or release. Use consistent UTM parameters and relevant Windows/IT communities; avoid mass posting and unsolicited promotion.

## CRM and lifecycle
Do not require a marketing account for local inspection. Capture contact information only for explicit support, beta or release opt-ins. Use pseudonymous IDs in the workbook, and store direct contact details only in an approved CRM with consent, purpose, access control and retention rules. Lifecycle: visitor → opted-in administrator → qualified evaluator → active deployment → contributor / customer.

## ROI and KPI definitions
For a technical workbench, track qualified evaluations, successful inventory/report workflows, repeat usage, issue resolution time and support burden alongside attributable sales.
- CTR = clicks / impressions.
- Lead rate = opted-in leads / relevant sessions.
- CAC = attributable marketing and sales spend / new customers.
- ROAS = attributed revenue / ad spend.
- ROI = (attributed gross profit − attributable campaign cost) / attributable campaign cost.
Use gross profit in ROI, define an attribution window and avoid equating downloads or stars with customer value.

## Google Sheets workbook
Copy `growth/google_sheets_dashboard.gs` into **Extensions → Apps Script** in a new Google Sheet and run `setupGrowthWorkbook()`. It creates Campaigns, CRM, Reputation, Content and Dashboard tabs with CTR, lead-rate, CAC, ROAS and gross-profit ROI formulas. It uses only the active spreadsheet and does not transmit data externally. Standardize `utm_source`, `utm_medium`, `utm_campaign` and optional `utm_content`; keep credentials and personal device/user data out of the workbook.

## Audit and rollout
Run `python growth/search_visibility_audit.py` from the repository root; use `--strict` in a release check.

1. Validate all product claims against implemented inspection behavior and documented limits.
2. Publish one verified host-inventory tutorial and one sanitized package-inspection demo.
3. Confirm public domain, canonical URLs, sitemap and Search Console property.
4. Use tagged campaign links and consent-aware CRM follow-up.
5. Review qualified evaluations, adoption and support friction monthly before scaling promotion.

**Primary conversion:** An administrator follows the supported inspection workflow and produces a bounded, reproducible inventory or package report.


## 2027 market positioning, enterprise offer and competitive plan

### Market position
Position OPlague as a **Windows device and driver evidence workbench for controlled hardware-lifecycle decisions**. It is not a full endpoint-management platform and should not compete head-on with broad configuration, patching or remote-management suites. The distinctive workflow is inspect → validate package evidence → match exact hardware identity → prepare a reviewed change → verify the resulting state.

**Primary buyers:** Windows infrastructure leads, managed service providers, OEM support teams, workstation labs and enterprise endpoint engineers. **Daily users:** desktop support, driver-packaging and hardware validation technicians.

### Competitive frame
The adjacent market includes Microsoft Intune and Action1 for broad endpoint management, plus focused utilities such as DriverStore Explorer for local Driver Store administration. These products establish the baseline for fleet coverage and device operations. OPlague should win a narrower job: transparent package inspection, exact device matching, bounded evidence and reviewable change plans. It should complement—not claim to replace—enterprise endpoint management. References: [Microsoft Intune](https://www.microsoft.com/en-us/security/business/microsoft-intune), [Action1](https://www.action1.com/), [DriverStore Explorer](https://github.com/lostindark/DriverStoreExplorer).

### Enterprise packaging
- **Technician:** local inventory, package inspection, signature metadata and exportable evidence.
- **IT Team (future):** reusable inspection policies, approved driver baselines, team report templates, package evidence retention and priority support.
- **Enterprise (gated):** self-hosted fleet inventory, RBAC, approval chains, audit exports, signed deployment bundles, offline/segmented-network operation, recovery evidence and a support SLA.

The packaged inspection adapters are not a qualified privileged mutation broker. Keep broad deployment, autonomous remediation, fleet orchestration and rollback guarantees out of the offer until the privileged broker, exact-plan authorization, backup, recovery and post-state verification are implemented and certified on supported Windows versions.

### SaaS fit and revenue model
Prefer **local-first plus self-hosted enterprise management** for the first commercial path. A cloud console is a later option only after the agent has secure identity, signed updates, tenant isolation, RBAC, immutable audit retention, data-minimization controls and a documented threat model. Do not upload device serials, installed-driver inventories or hardware fingerprints by default. Validate demand with MSP and enterprise pilots before choosing per-endpoint pricing. Early revenue can come from team licenses, deployment assistance and support.

### SEO and conversion architecture
Build a pillar page for Windows driver inventory and package evidence, with task pages for INF package inspection, Driver Store review, PnP hardware-ID matching, driver signature metadata, package integrity manifests and safe driver-change planning. Target phrases: Windows driver inspection tool, INF package analyzer, Windows device inventory, Driver Store audit, hardware ID matching, signed driver package validation. Conversion action: run a local inspection → export a sanitized evidence report → evaluate a controlled team workflow.

### Market activity: first 90 days
1. **Days 1–30:** publish a driver-audit checklist, a screen-recorded inspection walkthrough and an explicit feature matrix separating read-only inspection from approved device changes.
2. **Days 31–60:** recruit Windows technicians/MSPs for design-partner interviews; publish a sanitized package-analysis example and a Windows-version compatibility table.
3. **Days 61–90:** run a small supervised pilot on non-critical test devices, publish verified results and publish a release/security response note. Do not use customer device records as public proof without explicit permission and sanitization.

### Growth scorecard
Measure time to inventory, valid package parse rate, exact-match evidence rate, report export completion, operator approval completion, post-change verification success (only for qualified paths), issue resolution time and qualified MSP/team evaluations. Keep fleet coverage and false-match rates visible.

### Proof gates
Use explicit status labels for read-only, planning, approved transaction and verified post-state. Never claim malware detection, driver safety certification, universal compatibility or automatic rollback beyond the exact tested scenario.