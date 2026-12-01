"""CTP 4 - Exercise 3: pseudonymisation is NOT anonymisation.
Part A: an UNSALTED hash of an email is reversible by anyone who has a list of emails; an HMAC is not.
Part B: k-anonymity of a 'harmless' export (postal code + birth year + tier).
Run from 04_CTP4:  python pseudo_kanon.py
"""
import hashlib, hmac, os, re
import pandas as pd

c = pd.read_csv("../../shopfast-kit/data/customers.csv", dtype=str).drop_duplicates()
c["email"] = c["email"].str.strip().str.lower()
c = c[c["email"].notna() & (c["email"] != "")]

# ---------- Part A ----------
SECRET = os.environ.get("SHOPFAST_HMAC_KEY", "local-secret-kept-outside-git").encode()  # in prod: a vault key, never in Git
c["email_sha256"] = c["email"].map(lambda e: hashlib.sha256(e.encode()).hexdigest())            # what a junior ships
c["email_hmac"]   = c["email"].map(lambda e: hmac.new(SECRET, e.encode(), hashlib.sha256).hexdigest())

leaked = pd.read_csv("../../shopfast-kit/data/marketing_campaign_export.csv", dtype=str)
leaked_emails = leaked["email"].dropna().str.strip().str.lower()
lookup_sha = {hashlib.sha256(e.encode()).hexdigest(): e for e in leaked_emails}   # attacker can hash emails, not HMAC them
reid_plain = c["email_sha256"].isin(lookup_sha).sum()
reid_hmac  = c["email_hmac"].isin(lookup_sha).sum()
print(f"Part A - attacker has a list of {len(lookup_sha)} emails")
print(f"  plain SHA-256 re-identified : {reid_plain}")
print(f"  HMAC re-identified          : {reid_hmac}   (0 - the attacker does not have the secret key)")

# ---------- Part B ----------
c["birth_year"] = c["birth_date"].map(lambda v: int(re.search(r"(\d{4})", str(v)).group(1)) if re.search(r"(\d{4})", str(v)) else None)
def kstats(qi, label):
    k = c.groupby(qi)["customer_id"].transform("count")
    print(f"{label:<42} unique(k=1)={int((k==1).sum()):>4} | k<5={int((k<5).sum()):>4} | n={len(c)}")
    return k

print("\nPart B - k-anonymity on a 'harmless' export")
kstats(["postal_code", "birth_year", "loyalty_tier"], "B0 raw (postal, birth_year, tier)")
c["dept"]   = c["postal_code"].str.strip().str[:2]                     # B1: postal -> 2-digit department
c["decade"] = (c["birth_year"] // 10 * 10)                            # B1: birth year -> decade
kstats(["dept", "decade", "loyalty_tier"], "B1 (department, decade, tier)")
cc = {"fr":"FR","fra":"FR","france":"FR","de":"DE","deu":"DE","germany":"DE","allemagne":"DE",
      "es":"ES","espagne":"ES","spain":"ES","be":"BE","bel":"BE","belgium":"BE","belgique":"BE"}
c["cc"] = c["country"].str.strip().str.lower().map(cc)                 # B2: country instead of department
k2 = kstats(["cc", "decade", "loyalty_tier"], "B2 (country, decade, tier)")
kept = c[k2 >= 5]                                                      # B3: suppress groups with k < 5
print(f"B3 suppress k<5: lost {len(c)-len(kept)} of {len(c)} rows, kept {len(kept)} (k>=5 everywhere)")
