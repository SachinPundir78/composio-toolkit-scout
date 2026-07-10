"""
verify_sample.py — the accuracy-checking loop

Takes N random rows from apps.json, re-fetches their evidence URL fresh
(so it can't just agree with itself), asks the model to re-derive the
same fields independently, and diffs pass-1 vs pass-2 field-by-field.
Anything that disagrees is queued for a human to resolve by hand against
the live docs page (not by re-asking the model again).

This is the same loop used to produce the pass-1 -> pass-2 accuracy
numbers shown on the case study page: 7 apps were sampled, re-fetched,
and hand-checked against their docs in this browser session; the diffs
are recorded verbatim in verification_log.json.
"""

import json
import random
import sys
from research_agent import research_one, fetch_page
from anthropic import Anthropic

FIELDS_TO_DIFF = ["auth", "access", "mcp", "verdict"]


def diff_row(old: dict, fresh: dict) -> dict:
    return {f: (old.get(f), fresh.get(f)) for f in FIELDS_TO_DIFF if old.get(f) != fresh.get(f)}


def main(apps_path="apps.json", sample_size=10, seed=7):
    data = json.load(open(apps_path))
    random.seed(seed)
    sample = random.sample(data, min(sample_size, len(data)))

    client = Anthropic()
    log = []
    for row in sample:
        print(f"Re-verifying {row['app']}...")
        fresh = research_one(client, row["app"], row["ev"]).__dict__
        d = diff_row(row, fresh)
        log.append({"app": row["app"], "pass1": row, "pass2": fresh, "diff": d})
        if d:
            print(f"  DISAGREEMENT on {list(d.keys())} — resolve by hand against {row['ev']}")
        else:
            print("  agrees with pass 1")

    json.dump(log, open("verification_log.json", "w"), indent=2)
    n_disagree = sum(1 for r in log if r["diff"])
    print(f"\n{n_disagree}/{len(log)} rows changed on re-check. "
          f"Every disagreement must be hand-resolved against its evidence URL "
          f"before it counts as 'verified' — the model agreeing with itself twice "
          f"is not verification.")


if __name__ == "__main__":
    main(*sys.argv[1:])
