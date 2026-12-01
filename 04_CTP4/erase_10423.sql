-- CTP 4 - Exercise 4: erase customer 10423 (Camille Rousseau) with proof.
-- Request DSAR-2026-014 (GDPR art. 17). She has TWO accounts: 10423 and 11233 (same email).
-- One transaction. Every action is logged to governance.erasure_log (NO personal data in the log).
-- Run: docker exec -i shopfast-db psql -U shopfast_admin -d shopfast < erase_10423.sql

CREATE SCHEMA IF NOT EXISTS governance;
CREATE TABLE IF NOT EXISTS governance.erasure_log (
    id           serial PRIMARY KEY,
    logged_at    timestamptz DEFAULT now(),
    request_id   text,
    table_name   text,
    action       text,            -- DELETE / ANONYMISE / KEEP
    rows         int,
    legal_reason text
);

BEGIN;

-- Support tickets: her free-text messages (card numbers, etc.) -> DELETE (no legal basis to keep)
WITH d AS (DELETE FROM raw.support_tickets WHERE customer_id IN ('10423','11233') RETURNING 1)
INSERT INTO governance.erasure_log(request_id, table_name, action, rows, legal_reason)
SELECT 'DSAR-2026-014', 'raw.support_tickets', 'DELETE', count(*), 'No legal basis to keep; art. 17' FROM d;

-- Marketing list: objection + erasure -> DELETE
WITH d AS (DELETE FROM raw.marketing_campaign_export WHERE customer_id IN ('10423','11233') RETURNING 1)
INSERT INTO governance.erasure_log(request_id, table_name, action, rows, legal_reason)
SELECT 'DSAR-2026-014', 'raw.marketing_campaign_export', 'DELETE', count(*), 'Objection (art. 21) + erasure' FROM d;

-- Orders: KEEP the invoice for accounting (10 years) but ANONYMISE the personal link
WITH u AS (UPDATE raw.orders SET customer_id = NULL WHERE customer_id IN ('10423','11233') RETURNING 1)
INSERT INTO governance.erasure_log(request_id, table_name, action, rows, legal_reason)
SELECT 'DSAR-2026-014', 'raw.orders', 'ANONYMISE', count(*), 'Accounting retention 10 years (art. 6.1.c); link to person removed' FROM u;

-- Payments: KEEP (accounting 10 years); they link via order_id only, now unlinked from the person
INSERT INTO governance.erasure_log(request_id, table_name, action, rows, legal_reason)
SELECT 'DSAR-2026-014', 'raw.payments', 'KEEP', count(*), 'Accounting retention 10 years; linked via order_id only (now unlinked)'
FROM raw.payments p WHERE p.order_id IN (SELECT order_id FROM raw.orders WHERE customer_id IS NULL);

-- Customer accounts: DELETE both
WITH d AS (DELETE FROM raw.customers WHERE customer_id IN ('10423','11233') RETURNING 1)
INSERT INTO governance.erasure_log(request_id, table_name, action, rows, legal_reason)
SELECT 'DSAR-2026-014', 'raw.customers', 'DELETE', count(*), 'Account erasure (art. 17)' FROM d;

-- Analytics copy (derived from raw): DELETE her rows too
WITH d AS (DELETE FROM analytics.customers WHERE customer_id IN (10423, 11233) RETURNING 1)
INSERT INTO governance.erasure_log(request_id, table_name, action, rows, legal_reason)
SELECT 'DSAR-2026-014', 'analytics.customers', 'DELETE', count(*), 'Derived copy; rebuilt from raw' FROM d;

COMMIT;

-- Proof
SELECT table_name, action, rows, legal_reason FROM governance.erasure_log WHERE request_id='DSAR-2026-014' ORDER BY id;
