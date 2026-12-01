# Erasure runbook — request DSAR-2026-014 (Camille Rousseau)

**Deadline:** one month from receipt (GDPR art. 12.3) → **2027-01-01**
**Owner of the decision:** Head of Privacy · **DPO informed on:** 2026-12-01 · **Executed by (custodian):** Data Engineering

## 1. Identify the person (all accounts!)
| System / table | How we searched | IDs found |
|---|---|---|
| raw.customers | by customer_id and by lower(email) = camille.rousseau@orange.fr | **10423 and 11233** (two accounts, same email) |

## 2. Inventory of her data (lineage from CTP 3 + CM 2 inventory)
| Where | What | Action | Legal reason if kept | Rows |
|---|---|---|---|---|
| raw.customers | her two accounts | **DELETE** | — | 2 |
| raw.orders | her orders | **ANONYMISE** (customer_id → NULL) | Accounting retention 10 years (art. 6.1.c) | 9 |
| raw.payments | payments of those orders | **KEEP** (now unlinked) | Accounting retention 10 years | 9 |
| raw.support_tickets | her free-text messages | **DELETE** | — | 2 |
| raw.marketing_campaign_export | her marketing entry | **DELETE** | Objection (art. 21) | 1 |
| analytics.* / dbt DuckDB | derived copy | **DELETE** (rebuilt from raw) | — | 2 |
| CSV files, exports, OpenRefine projects | any local export containing her rows | **DELETE / re-export** | — | manual |
| Backups and logs | note the deletion; purge on normal backup rotation | **KEEP until rotation** | technical; no new PII written | — |

## 3. Execution
File `erase_10423.sql`, run **2026-12-01** by Data Engineering, in **one transaction**. Every action logged to `governance.erasure_log` (request_id, table, action, row count, legal reason — **no personal data**).

## 4. Verification (proof nothing is left)
All queries return **0**: customers by email, customers by id, support_tickets, marketing_export, orders still linked to her, analytics.customers. **9** orders remain but with `customer_id = NULL` (kept for accounting, unlinked). Her support-ticket free text (which held card numbers — CTP 2) is **deleted**, so a Presidio re-scan finds nothing about her.

## 5. Answer to the customer (5 lines)
> Dear Camille,
> We have erased your ShopFast account (both accounts under camille.rousseau@orange.fr), your 2 support messages and your marketing-list entry, and removed you from all promotional emails.
> We kept your 9 past orders and their payments for 10 years as French accounting law requires (art. 6.1.c), but removed every link to your identity, so they can no longer be traced back to you.
> Nothing identifying you remains in our analytics or marketing systems; the deletion was logged under request DSAR-2026-014 on 1 Dec 2026.
> For any question, contact our DPO at privacy@shopfast.example.
