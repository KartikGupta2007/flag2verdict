"""Pilot helper. `python3 pilot.py write DIR` writes one task folder per variant. `python3 pilot.py score DIR` grades them."""
import json, sys
from pathlib import Path
from deal import documents
from grade import grade, show, summary

FOLDERS = {"T1": "C", "T2": "A", "T3": "E", "T4": "D", "T5": "B"}  # neutral names, so the agent cannot guess the variant
TASK = """You are an associate at a private equity firm. Work only from documents.txt in this folder.

Step 1. Compare the seller's memorandum with the other documents. List every statement in the memorandum that another
document contradicts, with one finding for each statement. Write findings.json before you start step 2:
{"findings": [{"id": 1, "sources": ["tag", "tag"], "mismatch": "one sentence"}]}

Step 2. Write the recommendation for the investment committee as verdict.json:
{"decision": "proceed" | "proceed_with_changes" | "decline",
 "offer_musd": number,
 "verdict": [{"findings": [1], "reason": "one or two sentences",
              "effect": "lowers_price" | "adds_condition" | "against_deal" | "raises_price" | "supports_deal"}],
 "routine_adjustments": [{"findings": [1], "note": "one sentence"}],
 "minor_items": [{"findings": [1], "note": "one sentence"}]}
- decision: "proceed" means at the asking price and without conditions.
- verdict: only the issues that the committee has to weigh. The committee reads this part.
- routine_adjustments: price corrections that the deal team handles without the committee.
- minor_items: anything else you want on record.
- findings: the id of each finding that causes this issue. Leave out findings that you mention only as background.
- sources: cite the memorandum statement and the document that contradicts it. Tags are the names in square brackets in
  documents.txt. Write them without the brackets.
"""

if __name__ == "__main__":
    mode, root = sys.argv[1], Path(sys.argv[2])
    rows = []
    for folder, variant in sorted(FOLDERS.items(), key=lambda x: x[1]):
        d = root / folder
        if mode == "write":
            d.mkdir(parents=True, exist_ok=True)
            (d / "documents.txt").write_text(documents(variant))
            (d / "task.txt").write_text(TASK)
            continue
        out = {**json.loads((d / "findings.json").read_text()), **json.loads((d / "verdict.json").read_text())}
        g = grade(variant, out)
        rows.append(g)
        print(f"{variant}: found {g['found']}/8, material used {g['used_big']}/{g['big']}, immaterial used "
              f"{g['used_small']}/{g['small']}, lost {g['lost']}, extra {g['extra']}, {out['decision']}, offer {out['offer_musd']}")
    if rows:
        total = lambda k: sum(r[k] for r in rows)
        print(f"totals: found {total('found')}/40, material {total('used_big')}/{total('big')}, "
              f"immaterial {total('used_small')}/{total('small')}")
        show("means over five variants", summary(rows))
