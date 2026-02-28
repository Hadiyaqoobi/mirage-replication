#!/usr/bin/env python3
"""
export_for_paper.py — Generate paper-ready tables after both coders finish.

Outputs to results/:
  - irr_table.csv / irr_table.md  — comparison table
  - disagreements.csv             — passages where coders disagree
  - consensus_labels.json         — final gold standard
  - precision_recall_f1.csv       — P/R/F1 for each method vs human consensus
  - override_analysis.csv         — AI pre-fill override patterns
  - override_summary.md           — Paper-ready override analysis
"""
import json
import os
import csv
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
RESULTS = os.path.join(BASE, "results")

MODES = [
    "death_loops", "phantom_environment_bugs", "silent_regressions",
    "context_amnesia", "human_bail_out"
]

MODE_LABELS = {
    "death_loops": "Death Loops",
    "phantom_environment_bugs": "Phantom Env Bugs",
    "silent_regressions": "Silent Regressions",
    "context_amnesia": "Context Amnesia",
    "human_bail_out": "Human Bail-Out",
}


def kappa(y1, y2):
    n = len(y1)
    if n == 0:
        return 0.0
    po = sum(a == b for a, b in zip(y1, y2)) / n
    p1 = sum(y1) / n
    p2 = sum(y2) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    if pe == 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1 - pe)


def prf1(y_true, y_pred):
    tp = sum(t == 1 and p == 1 for t, p in zip(y_true, y_pred))
    fp = sum(t == 0 and p == 1 for t, p in zip(y_true, y_pred))
    fn = sum(t == 1 and p == 0 for t, p in zip(y_true, y_pred))
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    return precision, recall, f1


def main():
    os.makedirs(RESULTS, exist_ok=True)

    # Load data
    with open(os.path.join(DATA, "passages.json"), "r", encoding="utf-8") as f:
        passages = json.load(f)
    passages_by_id = {p["id"]: p for p in passages}

    c1_path = os.path.join(DATA, "annotations_coder1.json")
    c2_path = os.path.join(DATA, "annotations_coder2.json")

    for path, label in [(c1_path, "Coder 1"), (c2_path, "Coder 2")]:
        if not os.path.exists(path):
            print(f"ERROR: {label} annotations not found at {path}")
            return

    with open(c1_path, "r", encoding="utf-8") as f:
        c1 = json.load(f)
    with open(c2_path, "r", encoding="utf-8") as f:
        c2 = json.load(f)

    common = sorted(set(c1.keys()) & set(c2.keys()))
    print(f"Common passages: {len(common)}")

    if len(common) == 0:
        print("No common passages. Cannot generate results.")
        return

    # ── 1. Generate consensus labels ──────────────────────────────
    consensus = {}
    disagreements = []

    for pid in common:
        consensus[pid] = {"passage_id": pid, "modes": {}}
        for mode in MODES:
            v1 = c1[pid].get(mode, {}).get("present", 0)
            v2 = c2[pid].get(mode, {}).get("present", 0)
            if v1 == v2:
                consensus[pid]["modes"][mode] = {"value": v1, "status": "agreed"}
            else:
                consensus[pid]["modes"][mode] = {"value": None, "status": "disagreement"}
                p = passages_by_id.get(pid, {})
                disagreements.append({
                    "passage_id": pid,
                    "title": p.get("title", ""),
                    "mode": mode,
                    "coder1": v1,
                    "coder1_evidence": c1[pid].get(mode, {}).get("evidence", ""),
                    "coder2": v2,
                    "coder2_evidence": c2[pid].get(mode, {}).get("evidence", ""),
                })

    with open(os.path.join(RESULTS, "consensus_labels.json"), "w", encoding="utf-8") as f:
        json.dump(consensus, f, indent=2)
    print(f"Wrote consensus_labels.json ({len(consensus)} passages)")

    # ── 2. Export disagreements ───────────────────────────────────
    with open(os.path.join(RESULTS, "disagreements.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "passage_id", "title", "mode", "coder1", "coder1_evidence", "coder2", "coder2_evidence"
        ])
        writer.writeheader()
        writer.writerows(disagreements)
    print(f"Wrote disagreements.csv ({len(disagreements)} disagreements)")

    # ── 3. IRR table ──────────────────────────────────────────────
    irr_rows = []
    for mode in MODES:
        y1 = [c1[pid].get(mode, {}).get("present", 0) for pid in common]
        y2 = [c2[pid].get(mode, {}).get("present", 0) for pid in common]
        k = kappa(y1, y2)
        agree = sum(a == b for a, b in zip(y1, y2)) / len(y1) * 100
        prev = (sum(y1) + sum(y2)) / (2 * len(y1)) * 100

        consensus_y, llm3b_y, llm8b_y, dict_y, gemini_y = [], [], [], [], []

        for pid in common:
            cv = consensus[pid]["modes"][mode]
            if cv["status"] != "agreed":
                continue
            gt = cv["value"]
            consensus_y.append(gt)

            p = passages_by_id.get(pid, {})
            llm3b_y.append(1 if p.get("llm_3b", {}).get(mode, False) else 0)
            llm8b_y.append(1 if p.get("llm_8b", {}).get(mode, False) else 0)
            dict_y.append(1 if p.get("dict_cls", {}).get(mode, False) else 0)
            gemini_y.append(p.get("prefill", {}).get(mode, {}).get("present", 0))

        k_3b = kappa(consensus_y, llm3b_y) if len(consensus_y) > 0 else None
        k_8b = kappa(consensus_y, llm8b_y) if len(consensus_y) > 0 else None
        k_dict = kappa(consensus_y, dict_y) if len(consensus_y) > 0 else None
        k_gemini = kappa(consensus_y, gemini_y) if len(consensus_y) > 0 else None

        irr_rows.append({
            "mode": MODE_LABELS[mode],
            "human_kappa": f"{k:.3f}",
            "human_agreement": f"{agree:.1f}%",
            "prevalence": f"{prev:.1f}%",
            "kappa_vs_gemini": f"{k_gemini:.3f}" if k_gemini is not None else "—",
            "kappa_vs_3b": f"{k_3b:.3f}" if k_3b is not None else "—",
            "kappa_vs_8b": f"{k_8b:.3f}" if k_8b is not None else "—",
            "kappa_vs_dict": f"{k_dict:.3f}" if k_dict is not None else "—",
            "n_consensus": len(consensus_y),
        })

    # CSV
    with open(os.path.join(RESULTS, "irr_table.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "mode", "human_kappa", "human_agreement", "prevalence",
            "kappa_vs_gemini", "kappa_vs_3b", "kappa_vs_8b", "kappa_vs_dict", "n_consensus"
        ])
        writer.writeheader()
        writer.writerows(irr_rows)

    # Markdown
    with open(os.path.join(RESULTS, "irr_table.md"), "w", encoding="utf-8") as f:
        f.write("# Inter-Rater Reliability Results\n\n")
        f.write(f"**N** = {len(common)} passages, **Modes** = {len(MODES)}\n\n")
        f.write("| Failure Mode | Human K | Agreement | Prevalence | K vs Gemini | K vs 3B | K vs 8B | K vs Dict | N |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        for r in irr_rows:
            f.write(f"| {r['mode']} | {r['human_kappa']} | {r['human_agreement']} | "
                    f"{r['prevalence']} | {r['kappa_vs_gemini']} | {r['kappa_vs_3b']} | {r['kappa_vs_8b']} | "
                    f"{r['kappa_vs_dict']} | {r['n_consensus']} |\n")

    print("Wrote irr_table.csv and irr_table.md")

    # ── 4. Precision/Recall/F1 ────────────────────────────────────
    prf_rows = []
    methods = [
        ("Gemini-2.5-Pro", "prefill"),
        ("LLM-3B", "llm_3b"),
        ("LLM-8B", "llm_8b"),
        ("Dictionary", "dict_cls"),
    ]

    for mode in MODES:
        consensus_y = []
        method_preds = {name: [] for name, _ in methods}

        for pid in common:
            cv = consensus[pid]["modes"][mode]
            if cv["status"] != "agreed":
                continue
            gt = cv["value"]
            consensus_y.append(gt)

            p = passages_by_id.get(pid, {})
            for name, key in methods:
                if key == "prefill":
                    method_preds[name].append(p.get("prefill", {}).get(mode, {}).get("present", 0))
                else:
                    method_preds[name].append(1 if p.get(key, {}).get(mode, False) else 0)

        for name, _ in methods:
            if len(consensus_y) == 0:
                continue
            p, r, f = prf1(consensus_y, method_preds[name])
            prf_rows.append({
                "mode": MODE_LABELS[mode],
                "method": name,
                "precision": f"{p:.3f}",
                "recall": f"{r:.3f}",
                "f1": f"{f:.3f}",
                "n": len(consensus_y),
            })

    with open(os.path.join(RESULTS, "precision_recall_f1.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["mode", "method", "precision", "recall", "f1", "n"])
        writer.writeheader()
        writer.writerows(prf_rows)
    print(f"Wrote precision_recall_f1.csv ({len(prf_rows)} rows)")

    # ── 5. Override Analysis ──────────────────────────────────────
    override_rows = []

    for pid in common:
        p = passages_by_id.get(pid, {})
        for mode in MODES:
            c1_status = c1[pid].get(mode, {}).get("status", "confirmed")
            c2_status = c2[pid].get(mode, {}).get("status", "confirmed")
            c1_val = c1[pid].get(mode, {}).get("present", 0)
            c2_val = c2[pid].get(mode, {}).get("present", 0)
            prefill_was = c1[pid].get(mode, {}).get("prefill_was",
                          p.get("prefill", {}).get(mode, {}).get("present", 0))

            if c1_status == "overridden" or c2_status == "overridden":
                override_rows.append({
                    "passage_id": pid,
                    "title": p.get("title", ""),
                    "mode": MODE_LABELS[mode],
                    "ai_said": prefill_was,
                    "coder1": c1_val,
                    "coder1_status": c1_status,
                    "coder1_evidence": c1[pid].get(mode, {}).get("evidence", ""),
                    "coder2": c2_val,
                    "coder2_status": c2_status,
                    "coder2_evidence": c2[pid].get(mode, {}).get("evidence", ""),
                    "both_overrode": c1_status == "overridden" and c2_status == "overridden",
                    "disagree_on_override": c1_status != c2_status,
                })

    with open(os.path.join(RESULTS, "override_analysis.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "passage_id", "title", "mode", "ai_said",
            "coder1", "coder1_status", "coder1_evidence",
            "coder2", "coder2_status", "coder2_evidence",
            "both_overrode", "disagree_on_override"
        ])
        writer.writeheader()
        writer.writerows(override_rows)
    print(f"Wrote override_analysis.csv ({len(override_rows)} overrides)")

    # ── 6. Override Summary (markdown) ────────────────────────────
    both_overrides = [r for r in override_rows if r["both_overrode"]]
    disagree_overrides = [r for r in override_rows if r["disagree_on_override"]]

    with open(os.path.join(RESULTS, "override_summary.md"), "w", encoding="utf-8") as f:
        f.write("# AI Pre-fill Override Analysis\n\n")

        # Overall stats
        total_cls = len(common) * len(MODES)
        c1_overrides = sum(1 for r in override_rows if r["coder1_status"] == "overridden")
        c2_overrides = sum(1 for r in override_rows if r["coder2_status"] == "overridden")

        f.write(f"## Summary\n\n")
        f.write(f"- Total classifications: {total_cls} ({len(common)} passages x {len(MODES)} modes)\n")
        f.write(f"- Coder 1 overrides: {c1_overrides} ({c1_overrides/total_cls*100:.1f}%)\n")
        f.write(f"- Coder 2 overrides: {c2_overrides} ({c2_overrides/total_cls*100:.1f}%)\n")
        f.write(f"- Both coders overrode: {len(both_overrides)} (strongest AI errors)\n")
        f.write(f"- Disagreement on override: {len(disagree_overrides)} (ambiguous cases)\n\n")

        # Gemini accuracy vs consensus
        gemini_correct = 0
        gemini_total = 0
        for pid in common:
            p = passages_by_id.get(pid, {})
            for mode in MODES:
                cv = consensus[pid]["modes"][mode]
                if cv["status"] != "agreed":
                    continue
                gemini_total += 1
                gemini_val = p.get("prefill", {}).get(mode, {}).get("present", 0)
                if gemini_val == cv["value"]:
                    gemini_correct += 1

        if gemini_total > 0:
            f.write(f"## AI Pre-fill Accuracy\n\n")
            f.write(f"- Gemini 2.5 Pro accuracy vs human consensus: "
                    f"**{gemini_correct}/{gemini_total} ({gemini_correct/gemini_total*100:.1f}%)**\n\n")

        # Both coders overrode = strongest evidence of AI error
        if both_overrides:
            f.write(f"## Both Coders Overrode AI ({len(both_overrides)} cases)\n\n")
            f.write("| Passage | Mode | AI Said | Human Consensus |\n")
            f.write("|---|---|---|---|\n")
            for r in both_overrides:
                human = r["coder1"]  # both agreed since both overrode to same value (likely)
                f.write(f"| {r['passage_id']} | {r['mode']} | {r['ai_said']} | {human} |\n")
            f.write("\n")

        # Disagree on override = ambiguous cases
        if disagree_overrides:
            f.write(f"## Coders Disagree on Override ({len(disagree_overrides)} cases)\n\n")
            f.write("| Passage | Mode | AI Said | C1 | C1 Status | C2 | C2 Status |\n")
            f.write("|---|---|---|---|---|---|---|\n")
            for r in disagree_overrides:
                f.write(f"| {r['passage_id']} | {r['mode']} | {r['ai_said']} | "
                        f"{r['coder1']} | {r['coder1_status']} | "
                        f"{r['coder2']} | {r['coder2_status']} |\n")

    print("Wrote override_summary.md")
    print("\nDone! All results in results/")


if __name__ == "__main__":
    main()
