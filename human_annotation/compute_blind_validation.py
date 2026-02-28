#!/usr/bin/env python3
"""
compute_blind_validation.py — Validates that AI pre-fills did not anchor human coders.

Compares blind annotations (no AI) against pre-filled annotations (with AI)
for the same 30 passages, same coders.

Run: python compute_blind_validation.py
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
RESULTS = os.path.join(BASE, "results")

MODES = ["death_loops", "phantom_environment_bugs", "silent_regressions",
         "context_amnesia", "human_bail_out"]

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


def compute_kappa(labels_a, labels_b, passage_ids):
    results = {}
    all_a, all_b = [], []
    for mode in MODES:
        a = [labels_a[pid][mode] for pid in passage_ids
             if pid in labels_a and pid in labels_b]
        b = [labels_b[pid][mode] for pid in passage_ids
             if pid in labels_a and pid in labels_b]
        all_a.extend(a)
        all_b.extend(b)
        agree = sum(x == y for x, y in zip(a, b)) / len(a) * 100 if a else 0
        k = kappa(a, b)
        results[mode] = {"kappa": k, "agreement": agree, "n": len(a)}

    overall_k = kappa(all_a, all_b)
    overall_agree = sum(x == y for x, y in zip(all_a, all_b)) / len(all_a) * 100 if all_a else 0
    results["overall"] = {"kappa": overall_k, "agreement": overall_agree, "n": len(all_a)}
    return results


def extract_labels(annotations, passage_ids):
    labels = {}
    for pid in passage_ids:
        if pid not in annotations:
            continue
        labels[pid] = {}
        for mode in MODES:
            mdata = annotations[pid].get(mode, {})
            labels[pid][mode] = mdata.get("present", 0) if isinstance(mdata, dict) else 0
    return labels


def main():
    os.makedirs(RESULTS, exist_ok=True)

    # Load blind subset
    blind_path = os.path.join(DATA, "blind_subset.json")
    if not os.path.exists(blind_path):
        print("ERROR: data/blind_subset.json not found. Run select_blind_subset.py first.")
        return
    with open(blind_path, "r") as f:
        blind_ids = json.load(f)
    print(f"Blind subset: {len(blind_ids)} passages")

    # Load annotation files
    files = {
        "c1_pre": os.path.join(DATA, "annotations_coder1.json"),
        "c2_pre": os.path.join(DATA, "annotations_coder2.json"),
        "c1_blind": os.path.join(DATA, "annotations_coder1_blind.json"),
        "c2_blind": os.path.join(DATA, "annotations_coder2_blind.json"),
    }
    for key, path in files.items():
        if not os.path.exists(path):
            print(f"ERROR: {path} not found.")
            return

    c1_pre = json.load(open(files["c1_pre"], "r"))
    c2_pre = json.load(open(files["c2_pre"], "r"))
    c1_blind = json.load(open(files["c1_blind"], "r"))
    c2_blind = json.load(open(files["c2_blind"], "r"))

    c1p = extract_labels(c1_pre, blind_ids)
    c2p = extract_labels(c2_pre, blind_ids)
    c1b = extract_labels(c1_blind, blind_ids)
    c2b = extract_labels(c2_blind, blind_ids)

    common = sorted(set(c1b.keys()) & set(c2b.keys()) & set(c1p.keys()) & set(c2p.keys()))
    print(f"Common across all 4 annotation sets: {len(common)}")

    # 1. Blind IRR
    print("\n" + "=" * 70)
    print("1. BLIND INTER-RATER RELIABILITY (Coder 1 blind vs Coder 2 blind)")
    print("=" * 70)
    blind_irr = compute_kappa(c1b, c2b, common)
    for mode in MODES + ["overall"]:
        r = blind_irr[mode]
        label = MODE_LABELS.get(mode, "OVERALL")
        print(f"  {label:<35} K={r['kappa']:.3f}  agree={r['agreement']:.1f}%  N={r['n']}")

    # 2. Anchoring test: Coder 1
    print("\n" + "=" * 70)
    print("2. ANCHORING TEST: Coder 1 blind vs Coder 1 pre-filled")
    print("=" * 70)
    c1_anchor = compute_kappa(c1b, c1p, common)
    for mode in MODES + ["overall"]:
        r = c1_anchor[mode]
        label = MODE_LABELS.get(mode, "OVERALL")
        print(f"  {label:<35} K={r['kappa']:.3f}  agree={r['agreement']:.1f}%  N={r['n']}")

    # 3. Anchoring test: Coder 2
    print("\n" + "=" * 70)
    print("3. ANCHORING TEST: Coder 2 blind vs Coder 2 pre-filled")
    print("=" * 70)
    c2_anchor = compute_kappa(c2b, c2p, common)
    for mode in MODES + ["overall"]:
        r = c2_anchor[mode]
        label = MODE_LABELS.get(mode, "OVERALL")
        print(f"  {label:<35} K={r['kappa']:.3f}  agree={r['agreement']:.1f}%  N={r['n']}")

    # Paper sentence
    c1k = c1_anchor["overall"]["kappa"]
    c2k = c2_anchor["overall"]["kappa"]
    blind_k = blind_irr["overall"]["kappa"]
    anchoring = "no significant" if min(c1k, c2k) > 0.7 else "potential"

    paper_sentence = (
        f"To control for potential anchoring bias from AI pre-fills, we conducted "
        f"a blinded re-annotation of a stratified random subsample (N={len(common)}, seed=99) "
        f"without AI assistance. Blinded inter-rater reliability was k={blind_k:.3f}. "
        f"Agreement between blinded and pre-filled annotations was k={c1k:.3f} (Coder 1) "
        f"and k={c2k:.3f} (Coder 2), indicating {anchoring} anchoring effect."
    )

    print("\n" + "=" * 70)
    print("PAPER-READY SENTENCE:")
    print("=" * 70)
    print(paper_sentence)

    # Save report
    report = f"""# Blind Validation Report

## Summary
- Blind subset: {len(common)} passages (10 positive_rich, 10 borderline, 10 negative)
- Seed: 99

## 1. Blind Inter-Rater Reliability
| Mode | K | Agreement | N |
|---|---|---|---|
"""
    for mode in MODES + ["overall"]:
        r = blind_irr[mode]
        label = MODE_LABELS.get(mode, "OVERALL")
        report += f"| {label} | {r['kappa']:.3f} | {r['agreement']:.1f}% | {r['n']} |\n"

    report += f"""
## 2. Anchoring Test: Coder 1 (blind vs pre-filled)
| Mode | K | Agreement | N |
|---|---|---|---|
"""
    for mode in MODES + ["overall"]:
        r = c1_anchor[mode]
        label = MODE_LABELS.get(mode, "OVERALL")
        report += f"| {label} | {r['kappa']:.3f} | {r['agreement']:.1f}% | {r['n']} |\n"

    report += f"""
## 3. Anchoring Test: Coder 2 (blind vs pre-filled)
| Mode | K | Agreement | N |
|---|---|---|---|
"""
    for mode in MODES + ["overall"]:
        r = c2_anchor[mode]
        label = MODE_LABELS.get(mode, "OVERALL")
        report += f"| {label} | {r['kappa']:.3f} | {r['agreement']:.1f}% | {r['n']} |\n"

    report += f"""
## Paper-Ready Sentence
{paper_sentence}

## Interpretation
- If blind vs pre-filled K > 0.8: No anchoring effect. Pre-fills were irrelevant.
- If blind vs pre-filled K = 0.5-0.8: Mild anchoring, but results still valid.
- If blind vs pre-filled K < 0.5: Significant anchoring. Must use blind labels as gold standard.
"""

    with open(os.path.join(RESULTS, "blind_validation.md"), "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\nSaved: results/blind_validation.md")


if __name__ == "__main__":
    main()
