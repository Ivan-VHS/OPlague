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
