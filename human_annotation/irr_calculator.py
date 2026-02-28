#!/usr/bin/env python3
"""
irr_calculator.py — Run AFTER both coders complete their annotations.
Input: coding_spreadsheet.csv (with C1 and C2 columns filled)
Output: irr_results.md
"""
import pandas as pd
from sklearn.metrics import cohen_kappa_score
import numpy as np
import sys

def compute_irr(csv_path):
    df = pd.read_csv(csv_path)
    modes = ["death_loops", "phantom_env_bugs", "silent_regressions",
             "context_amnesia", "human_bail_out"]

    results = {}
    for mode in modes:
        c1_col = f"C1_{mode}"
        c2_col = f"C2_{mode}"
        if c1_col not in df.columns or c2_col not in df.columns:
            print(f"WARNING: Missing columns for {mode}")
            continue
        c1 = pd.to_numeric(df[c1_col], errors='coerce').fillna(0).astype(int).values
        c2 = pd.to_numeric(df[c2_col], errors='coerce').fillna(0).astype(int).values
        kappa = cohen_kappa_score(c1, c2)
        agree = np.mean(c1 == c2) * 100
        prev = (np.mean(c1) + np.mean(c2)) / 2 * 100
        both_positive = int(np.sum((c1 == 1) & (c2 == 1)))
        results[mode] = {
            "kappa": kappa, "agreement_pct": agree, "prevalence_pct": prev,
            "c1_positive": int(np.sum(c1 == 1)), "c2_positive": int(np.sum(c2 == 1)),
            "both_positive": both_positive, "n": len(c1)
        }

    all_c1 = np.concatenate([pd.to_numeric(df[f"C1_{m}"], errors='coerce').fillna(0).astype(int).values for m in modes])
    all_c2 = np.concatenate([pd.to_numeric(df[f"C2_{m}"], errors='coerce').fillna(0).astype(int).values for m in modes])
    overall_kappa = cohen_kappa_score(all_c1, all_c2)

    with open("irr_results.md", "w") as f:
        f.write("# Inter-Rater Reliability Results\n\n")
        f.write(f"**N** = {results[modes[0]]['n']} passages, **Modes** = {len(modes)}\n\n")
        f.write("## Per-Mode Agreement\n\n")
        f.write("| Mode | Kappa | Agreement | C1+ | C2+ | Both+ | Prevalence |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for mode, r in results.items():
            f.write(f"| {mode} | {r['kappa']:.3f} | {r['agreement_pct']:.1f}% | "
                    f"{r['c1_positive']} | {r['c2_positive']} | {r['both_positive']} | "
                    f"{r['prevalence_pct']:.1f}% |\n")
        f.write(f"\n**Overall Kappa** = {overall_kappa:.3f}\n")
        f.write("\n## Interpretation\n")
        f.write("- Kappa > 0.80: Almost perfect\n- Kappa 0.61-0.80: Substantial\n")
        f.write("- Kappa 0.41-0.60: Moderate\n- Kappa 0.21-0.40: Fair\n- Kappa < 0.20: Slight/poor\n")
    print(f"Overall Kappa: {overall_kappa:.3f}")
    for mode, r in results.items():
        print(f"  {mode}: Kappa={r['kappa']:.3f}, Agreement={r['agreement_pct']:.1f}%")
    return results, overall_kappa

if __name__ == "__main__":
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "coding_spreadsheet.csv"
    compute_irr(csv_path)
