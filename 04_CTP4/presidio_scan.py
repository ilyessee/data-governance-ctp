"""CTP 4 - Exercise 1b: find PII hidden in free text with Microsoft Presidio.
Run from 04_CTP4:  python presidio_scan.py

Pipeline: analyze each ticket text once with ALL entities (naive), then TUNE
(drop the noisy DATE_TIME/LOCATION that fire on order numbers), then REDACT.
"""
import re
import pandas as pd
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_analyzer.predefined_recognizers import PhoneRecognizer
from presidio_anonymizer import AnonymizerEngine

# small English model (fits 8 GB laptops)
nlp = NlpEngineProvider(nlp_configuration={"nlp_engine_name": "spacy",
      "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]}).create_engine()
analyzer = AnalyzerEngine(nlp_engine=nlp, supported_languages=["en"])

# TODO 2: ShopFast also sells in Belgium and Spain -> add their phone formats
print("Default phone regions:", PhoneRecognizer().supported_regions)
analyzer.registry.add_recognizer(PhoneRecognizer(supported_regions=["BE", "ES"], supported_language="en"))

ALL = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE", "CREDIT_CARD", "DATE_TIME", "LOCATION"]
# TODO 4: tuned set per column - drop DATE_TIME (fires on order numbers) and LOCATION (noisy); keep the real leaks
TUNED = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE", "CREDIT_CARD"]

df = pd.read_csv("../../shopfast-kit/data/support_tickets.csv", dtype=str).fillna("")

# --- single analyze pass (store results, reuse for naive findings + tuned redaction) ---
analyzed = []   # (ticket_id, col, text, [RecognizerResult])
for _, row in df.iterrows():
    for col in ["message", "agent_notes"]:
        res = analyzer.analyze(text=row[col], language="en", entities=ALL, score_threshold=0.4)
        analyzed.append((row["ticket_id"], col, row[col], res))

def to_rows(keep=None):
    out = []
    for tid, col, text, res in analyzed:
        for r in res:
            if keep is None or r.entity_type in keep:
                out.append({"ticket_id": tid, "column": col, "entity": r.entity_type,
                            "text": text[r.start:r.end], "score": round(r.score, 2)})
    return pd.DataFrame(out)

naive = to_rows(); naive.to_csv("pii_findings.csv", index=False)
tuned = to_rows(TUNED); tuned.to_csv("pii_findings_tuned.csv", index=False)

print("\n=== NAIVE (all entities) ===\n", naive.groupby(["entity"]).size().to_string())
# TODO 3: precision on the noisy entities
dt = naive[naive.entity == "DATE_TIME"]["text"]
dt_fake = dt.str.fullmatch(r"[\s\d#\-/]+").sum()          # pure numbers/order refs = not a real date
per = naive[naive.entity == "PERSON"]["text"]
print(f"\nDATE_TIME findings: {len(dt)} | look like order numbers (not real PII): {dt_fake}")
print(f"PERSON findings: {len(per)}")
print("\n=== TUNED (real PII only) ===\n", tuned.groupby(["entity"]).size().to_string())

# TODO 5: redact message + agent_notes with the tuned entities
anonymizer = AnonymizerEngine()
red = {}
for tid, col, text, res in analyzed:
    kept = [r for r in res if r.entity_type in TUNED]
    red[(tid, col)] = anonymizer.anonymize(text=text, analyzer_results=kept).text if kept else text
out = df.copy()
out["message"] = [red[(t, "message")] for t in df["ticket_id"]]
out["agent_notes"] = [red[(t, "agent_notes")] for t in df["ticket_id"]]
out.to_csv("support_tickets_redacted.csv", index=False)
print("\nWritten: pii_findings.csv, pii_findings_tuned.csv, support_tickets_redacted.csv")
