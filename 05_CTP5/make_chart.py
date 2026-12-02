# -*- coding: utf-8 -*-
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SNAP = "/Users/ilyesseessalihi/Downloads/CTP 5 starter files-20261202/governance_metrics_snapshots.csv"
s = list(csv.DictReader(open(SNAP)))
weeks = [r["week"].replace("2026-", "") for r in s]

def series(a, b):
    return [(100 * int(r[a]) / int(r[b]) if int(r[b]) else None) for r in s]

kpis = [
    ("Ownership coverage", "models_with_owner", "models_total", 95),
    ("Documentation coverage", "columns_documented", "columns_total", 90),
    ("PII protection", "pii_columns_masked_for_analysts", "pii_columns_total", 100),
    ("Quality test pass rate", "quality_tests_passing", "quality_tests_total", 95),
    ("Timeliness", "gold_loads_on_time", "gold_loads_total", 95),
    ("Access review", "access_grants_reviewed_last_90d", "open_access_grants", 90),
    ("DSAR on time", "dsar_closed_within_30d", "dsar_received", 100),
]

fig, ax = plt.subplots(figsize=(9, 5))
for name, a, b, t in kpis:
    ax.plot(weeks, series(a, b), marker="o", linewidth=2, label=name)
ax.set_title("ShopFast — Governance KPI trend (W43 to W48)", fontsize=13, fontweight="bold")
ax.set_ylabel("% of target metric")
ax.set_ylim(-5, 105)
ax.grid(True, alpha=0.3)
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig("/private/tmp/claude-501/-Users-ilyesseessalihi-Library-CloudStorage-OneDrive-Efrei-Ilyesse-I3-S9-Data-Management---Ethics/1d147399-7b86-48e0-962f-54f50349d3f2/scratchpad/ctp5/kpi_trend.png", dpi=150)
print("chart saved")
