# ShopFast — Data Retention Policy (draft)

**Version:** 1.0 · **Owner:** Head of Privacy · **Approved by DPO on:** 2026-12-01 · **Review:** every 12 months

## 1. Purpose and scope
This policy applies GDPR art. 5.1.e ("storage limitation"): personal data is kept only as long as the purpose requires, then deleted or anonymised. It covers the ShopFast PostgreSQL database (schemas `raw`, `analytics`), the dbt/DuckDB layer, local exports (CSV, OpenRefine) and backups/logs.

## 2. Retention schedule
| Data category | Example tables | Retention period | Starts from | Legal or business reason | Action at the end |
|---|---|---|---|---|---|
| Customer account | raw.customers | 3 years | last activity / account closure | contract + legitimate interest (6.1.b/f) | delete or anonymise |
| Orders & invoices | raw.orders, raw.payments | 10 years | invoice date | French accounting law (Code de commerce L123-22, art. 6.1.c) | **anonymise** (keep figures, drop personal link) |
| Support tickets | raw.support_tickets | 3 years | ticket closure | legitimate interest / dispute handling | delete |
| Marketing lists | raw.marketing_campaign_export | until consent withdrawn, else 2 years | last consent / interaction | consent (6.1.a) | delete |
| Analytics aggregates | analytics.*, marts | while derived & aggregated | each rebuild | no direct PII; rebuilt from raw | refresh / anonymise |
| Logs & backups | governance.erasure_log, DB backups | logs 1 year · backups 35-day rotation | creation | security & accountability (6.1.f) | delete on rotation |

## 3. Legal hold
Deletion is **suspended** for data under a dispute, audit, or police/legal request. Only the **DPO (with Legal)** may place or lift a hold; it is recorded in a legal-hold register with the reason, scope and dates. A scheduled purge **must skip** any dataset under hold.

## 4. Roles (RACI)
| Task | Owner (Head of Privacy) | DPO | Custodian (Data Eng.) | Steward |
|---|---|---|---|---|
| Define the policy | **A/R** | C | C | C |
| Approve it | A | **R** | I | I |
| Run the purge job | I | C | **A/R** | C |
| Check it ran & report | A | C | C | **R** |

## 5. Evidence
Every deletion/anonymisation is written to `governance.erasure_log` (table, action, row count, legal reason — no personal data). The scheduled purge job logs its runs, and this policy is versioned in Git and reviewed in pull requests.

---
## Debrief
- **Which control would have stopped the CM's ticket DATA-482?** A **data dictionary unit + range test** on `amount` ("euros, not cents") plus **access control** (analysts never see raw payments) — the CTP 2–4 chain.
- **One thing ShopFast must do this week:** schedule the **retention purge job** and run the first **access-test + erasure-log review**, so storage-limitation and least-privilege are proven, not just written.
