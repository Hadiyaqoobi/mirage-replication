#!/usr/bin/env python3
"""
select_blind_subset.py — Select 30 passages for blinded re-annotation.
Stratified sample: 10 positive_rich, 10 borderline, 10 negative.
Ensures at least 2 passages with Gemini Present are included.
"""
import json
import os
import random

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

MODES = ["death_loops", "phantom_environment_bugs", "silent_regressions",
         "context_amnesia", "human_bail_out"]

SEED = 99


def main():
    with open(os.path.join(DATA, "passages.json"), "r", encoding="utf-8") as f:
        passages = json.load(f)

    # Load both coders' annotations to find common completed passages
    c1_path = os.path.join(DATA, "annotations_coder1.json")
    c2_path = os.path.join(DATA, "annotations_coder2.json")

    with open(c1_path, "r", encoding="utf-8") as f:
        c1 = json.load(f)
    with open(c2_path, "r", encoding="utf-8") as f:
        c2 = json.load(f)

    common_ids = set(c1.keys()) & set(c2.keys())
    print(f"Common completed passages: {len(common_ids)}")

    # Group by stratum
    by_stratum = {"positive_rich": [], "borderline": [], "negative": []}
    gemini_present_ids = []

    for p in passages:
        if p["id"] not in common_ids:
            continue
        by_stratum[p["stratum"]].append(p["id"])
        # Check if Gemini flagged any mode as Present
        pf = p.get("prefill", {})
        for mode in MODES:
            if pf.get(mode, {}).get("present", 0) == 1:
                gemini_present_ids.append(p["id"])
                break

    for s, ids in by_stratum.items():
        print(f"  {s}: {len(ids)} available")
    print(f"  Gemini Present passages: {len(gemini_present_ids)} — {gemini_present_ids}")

    # Stratified sample
    rng = random.Random(SEED)
    selected = []

    for stratum, count in [("positive_rich", 10), ("borderline", 10), ("negative", 10)]:
        pool = by_stratum[stratum]
        rng.shuffle(pool)
        selected.extend(pool[:count])

    # Ensure at least 2 Gemini Present passages are included
    selected_set = set(selected)
    included_present = [pid for pid in gemini_present_ids if pid in selected_set]

    if len(included_present) < 2:
        needed = 2 - len(included_present)
        missing = [pid for pid in gemini_present_ids if pid not in selected_set]
        for pid in missing[:needed]:
            # Find stratum of this passage and swap out last non-present from that stratum
            p = next(p for p in passages if p["id"] == pid)
            stratum_members = [s for s in selected if
                               any(pp["id"] == s and pp["stratum"] == p["stratum"]
                                   for pp in passages) and s not in gemini_present_ids]
            if stratum_members:
                selected.remove(stratum_members[-1])
                selected.append(pid)
                print(f"  Swapped {stratum_members[-1]} for {pid} (Gemini Present)")

    # Sort for readability
    selected.sort(key=lambda x: int(x[1:]))

    # Verify
    final_present = [pid for pid in gemini_present_ids if pid in set(selected)]
    strata_counts = {}
    for pid in selected:
        p = next(pp for pp in passages if pp["id"] == pid)
        strata_counts[p["stratum"]] = strata_counts.get(p["stratum"], 0) + 1

    print(f"\nSelected {len(selected)} passages:")
    for s, c in sorted(strata_counts.items()):
        print(f"  {s}: {c}")
    print(f"  Includes Gemini Present: {len(final_present)} — {final_present}")

    # Save
    out_path = os.path.join(DATA, "blind_subset.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(selected, f, indent=2)
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
