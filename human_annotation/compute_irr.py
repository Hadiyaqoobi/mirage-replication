#!/usr/bin/env python3
"""
compute_irr.py — Compute inter-rater reliability from JSON annotations.
Run at any time to check partial or final agreement.

Usage: python compute_irr.py
"""
import json
import os
import sys

def compute_kappa_manual(y1, y2):
    """Compute Cohen's Kappa without sklearn dependency."""
    n = len(y1)
    if n == 0:
        return 0.0

    # Observed agreement
    agree = sum(a == b for a, b in zip(y1, y2))
    po = agree / n

    # Expected agreement
    p1_pos = sum(y1) / n
    p2_pos = sum(y2) / n
    pe = p1_pos * p2_pos + (1 - p1_pos) * (1 - p2_pos)

    if pe == 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1 - pe)


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    c1_path = os.path.join(base, "data", "annotations_coder1.json")
    c2_path = os.path.join(base, "data", "annotations_coder2.json")

    if not os.path.exists(c1_path):
        print("No annotations_coder1.json found yet.")
        return
    if not os.path.exists(c2_path):
        print("No annotations_coder2.json found yet.")
        return

    with open(c1_path, "r", encoding="utf-8") as f:
        c1 = json.load(f)
    with open(c2_path, "r", encoding="utf-8") as f:
        c2 = json.load(f)

    modes = [
        "death_loops", "phantom_environment_bugs", "silent_regressions",
        "context_amnesia", "human_bail_out"
    ]

    # Get passages both coders have completed
    common = sorted(set(c1.keys()) & set(c2.keys()))
    print(f"\nInter-Rater Reliability (N={len(common)} passages)\n{'='*50}")

    if len(common) == 0:
        print("No common passages annotated yet.")
        return

    all_y1, all_y2 = [], []

    for mode in modes:
        y1 = [c1[pid].get(mode, {}).get("present", 0) for pid in common]
        y2 = [c2[pid].get(mode, {}).get("present", 0) for pid in common]
        kappa = compute_kappa_manual(y1, y2)
        agree = sum(a == b for a, b in zip(y1, y2)) / len(y1) * 100
        c1_pos = sum(y1)
        c2_pos = sum(y2)
        both_pos = sum(a == 1 and b == 1 for a, b in zip(y1, y2))

        print(f"  {mode:30s}  Kappa={kappa:+.3f}  Agree={agree:5.1f}%  "
              f"C1+={c1_pos:2d}  C2+={c2_pos:2d}  Both+={both_pos:2d}")

        all_y1.extend(y1)
        all_y2.extend(y2)

    overall = compute_kappa_manual(all_y1, all_y2)
    overall_agree = sum(a == b for a, b in zip(all_y1, all_y2)) / len(all_y1) * 100
    print(f"\n  {'OVERALL':30s}  Kappa={overall:+.3f}  Agree={overall_agree:5.1f}%")

    print(f"\n  Coder 1: {len(c1)} passages annotated")
    print(f"  Coder 2: {len(c2)} passages annotated")

    # Interpretation
    print(f"\n  Interpretation guide:")
    print(f"    Kappa > 0.80: Almost perfect")
    print(f"    Kappa 0.61-0.80: Substantial")
    print(f"    Kappa 0.41-0.60: Moderate")
    print(f"    Kappa 0.21-0.40: Fair")
    print(f"    Kappa < 0.20: Slight/poor")


if __name__ == "__main__":
    main()
