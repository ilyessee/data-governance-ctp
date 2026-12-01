# Ex 3 — When is an export anonymous enough to leave ShopFast?

1. **Pseudonymisation ≠ anonymisation.** A plain SHA-256 of an email is reversed by anyone holding a list of emails (here **604 customers re-identified** from a 600-email leak) → it is still personal data, all GDPR rules apply. An **HMAC with a secret key kept outside Git** gives **0 re-identifications** (the attacker lacks the key).
2. **A "harmless" export is not anonymous.** On `postal_code + birth_year + loyalty_tier`, **1079 of 1185 rows are unique (k=1)** → each person is findable. Generalising to `country + decade + tier` and **suppressing the groups with k<5** (−160 rows) makes every remaining row look like at least 5 others.
3. **Rule:** an export may leave ShopFast only when **no row is identifiable alone or by combination** — i.e. **k ≥ 5** on every quasi-identifier **and** no reversible pseudonym. Statistics offices never publish groups smaller than 5–10 people.
