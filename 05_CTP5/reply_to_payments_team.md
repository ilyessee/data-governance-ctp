# Reply to the payments team — how to ship "cents" safely

Hi payments team,

We can't rename `amount` to cents in place: that's a **breaking change** (`datacontract breaking` returns exit 1, "Removed property amount"), and it's exactly the incident we're guarding against. Here is the safe path, over two versions:

1. **v1.1.0 (non-breaking):** add `amount_cents` as a **new optional field** (integer, cents). Keep `amount` (EUR) untouched. Consumers keep working; `datacontract breaking` returns exit 0.
2. **Migrate:** announce the change, mark `amount` `deprecated: true` with a **removal date at least 30 days out**, and give consumers (data team `fct_orders`, Finance) that window to switch their queries to `amount_cents`.
3. **v2.0.0 (breaking):** only **after** the deprecation date and once consumers confirm, remove `amount`. This needs the producer owner **+ both consumers + the Lead** to approve (contract policy §3).

So: new optional field now → migrate → remove the old one later. Never a silent in-place unit switch.

— Ilyesse (Owner & Lead)
