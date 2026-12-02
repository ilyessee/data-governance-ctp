# ShopFast — Data Quality Policy (1 page)

**Version** 1.0 · **Owner** Ilyesse ESSALIHI (Data Owner & Lead) · **Approved by the Data Council on** 2026-12-02 · **Review** every 12 months

## 1. Purpose
A payment batch once arrived with amounts in **cents instead of euros** (×100); every value stayed "valid" yet 100× wrong, and it reached production in silence. This policy exists so that data ShopFast relies on for money and reporting is **correct, owned and tested before it is used**, and so a breaking change is blocked before production, never discovered after.

## 2. Scope
Applies to all **gold** (business-critical) data products: Orders, Payments, Shipping. Silver/raw staging data is **out of scope** for the hard thresholds below, but must still carry an owner before it can be promoted to gold.

## 3. Principles (policy = WHAT, not HOW)
- Every gold dataset has a **named owner and steward**; no owner → not gold.
- Gold data is **tested against a contract before use**; untested data is not trusted.
- Units and meaning are **explicit** (amounts in EUR, not cents) and part of the contract.
- A **breaking change** ships only with a new major version, a migration plan and a deprecation period.
- **Doubt → quarantine**, never a silent fix on money or dates; personal data is minimised.

## 4. Standards (measurable rules that apply everywhere)
| Dimension | Standard | Threshold |
|---|---|---|
| Completeness | Mandatory fields are filled | ≥ 99 % non-null |
| Uniqueness | Primary keys are unique | 100 % unique |
| Validity | Values in allowed set / range (e.g. amount ≤ 2000 EUR, currency = EUR, status in set) | 0 violations |
| Timeliness | Gold loads delivered on time (daily before 06:00 Europe/Paris) | ≥ 95 % on time |

## 5. Roles (RACI)
| Activity | Owner | Steward | Custodian | Data Council |
|---|---|---|---|---|
| Define the quality standards & policy | A/R | C | C | C |
| Write & maintain the contract (schema, units, SLA) | I | A/R | C | I |
| Run the quality tests in CI | I | C | A/R | I |
| Approve a breaking change | A | R | C | I |
| Handle a quality incident | A | R | R | I |

## 6. Incident handling
Severity follows the **CTP 2 severity table**. Critical (wrong money, PII leak) → alert the Owner + Steward **immediately**, block the load, quarantine the batch. High → alert within the day, quarantine. Medium/Low → log and fix in the next release. Quarantine = **isolate + log + alert + review**, never a silent delete.

## 7. Procedures (HOW — links)
Contracts in Git (`contracts/*.yaml`), CI workflow (`.github/workflows/data-contracts.yml`: lint → test → breaking), pytest suite (`tests/`), CI runbook (`docs/runbook_ci.md`), glossary (`docs/glossary.md`).

## 8. Exceptions and review
Only the **Data Owner** (with Data Council informed) may grant an exception, in writing, for a **maximum of 30 days**, logged in `governance/decisions.md`. The policy is reviewed every 12 months or after any critical incident.
