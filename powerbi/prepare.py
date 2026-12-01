"""Write the CSVs behind the Power BI dashboard. Run: python powerbi/prepare.py
Reads src/lib/results.ts, which m7_build_site_data.py generates from the committed
result files, so every number here matches the site and FINDINGS.md.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)

src = (ROOT / "src/lib/results.ts").read_text(encoding="utf-8")
body = src[src.index("{", src.index("RESULTS =")):src.rindex("}") + 1]
R = json.loads(body)
H = pd.DataFrame(R["hazards"])

# Score per hazard: rank correlation of expected vs realized county loss, with its interval.
hz = H[["name", "code", "rho", "lb", "ub", "verdict", "ealShare"]].rename(
    columns={"name": "hazard", "rho": "score", "ealShare": "eal_share"})
hz["verdict"] = hz["verdict"].map({"WEAK": "Weak", "NOT SUPPORTED": "Not supported"})
hz.to_csv(OUT / "hazards.csv", index=False)

# Index minus the past decade (naive extrapolation): > 0 means the index does better.
g = H.dropna(subset=["aucIndex", "magIndex"])
gaps = pd.concat([
    pd.DataFrame({"hazard": g["name"], "test": "Locating: which counties get hit", "test_order": 1,
                  "gap": g["aucIndex"] - g["aucNaive"]}),
    pd.DataFrame({"hazard": g["name"], "test": "Sizing: how big the loss is", "test_order": 2,
                  "gap": g["magIndex"] - g["magNaive"]}),
])
gaps.to_csv(OUT / "gaps.csv", index=False)

c = R["coverage"]
pd.DataFrame({"part": ["Testable", "Earthquake", "Coastal flood", "Other untestable"],
              "part_order": [1, 2, 3, 4],
              "share": [c["testable"], c["earthquake"], c["coastalExcluded"], c["otherUntestable"]]}
             ).to_csv(OUT / "coverage.csv", index=False)

fl = R["flood"]
LABELS = {"Index EAL, riverine": "Index (riverine)", "Index EAL, riverine + coastal": "Index (+ coastal)",
          "Naive, same instrument": "Past decade, same record", "Naive, other instrument": "Past decade, other record"}
pd.DataFrame([{"comparison": LABELS[r["label"]], "comp_order": i, "record": rec, "score": r[k]}
              for i, r in enumerate(fl["rows"])
              for rec, k in [("Scored on NFIP claims", "nfip"), ("Scored on NOAA records", "noaa")]]
             ).to_csv(OUT / "flood.csv", index=False)

pd.DataFrame([{"national_eal_bn": R["nationalEal"], "flood_agreement": fl["instrumentAgreement"]}]
             ).to_csv(OUT / "facts.csv", index=False)

wins_loc = int((gaps.query("test_order == 1")["gap"] > 0).sum())
wins_size = int((gaps.query("test_order == 2")["gap"] > 0).sum())
print(f"hazards {len(hz)}  best {hz.score.max():.2f}  over 0.5: {(hz.score >= 0.5).sum()}")
print(f"beats past decade: locating {wins_loc}/{len(g)}, sizing {wins_size}/{len(g)}")
print(f"testable {c['testable']}%  flood agreement {fl['instrumentAgreement']}")
