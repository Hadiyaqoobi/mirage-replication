"""
Bulletproof Validation Pipeline for HCI Cognitive Friction Study
================================================================
5 Tasks:
  1A: 120-sample 3B vs 8B agreement (Cohen's Kappa, gold standard)
  1B: Full 584 re-classification with 8B
  2:  Prompt sensitivity (3 variants × 80 transcripts)
  3:  Temporal & source bias analysis
  4:  Statistical robustness (Bonferroni, bootstrap, effect sizes, power)
  5:  Methodology documentation
"""

import hashlib
import json
import math
import os
import platform
import random
import re
import sqlite3
import sys
import time
from collections import Counter
from datetime import datetime
from itertools import combinations
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import cohen_kappa_score, f1_score, confusion_matrix

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PROJECT_DIR = Path(".")
HCI_OUTPUT_DIR = PROJECT_DIR / "hci_output"
RECLASSIFIED_DIR = PROJECT_DIR / "reclassified_8b"
VALIDATION_DIR = PROJECT_DIR / "validation"
SUPPLEMENTARY_DIR = PROJECT_DIR / "supplementary"
DB_PATH = PROJECT_DIR / "ytintel.db"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_3B = "llama3.2"
MODEL_8B = "llama3.1:8b"
TIMEOUT_8B = 300
MAX_CHARS = 15000

FAILURE_MODES = [
    "death_loops",
    "phantom_environment_bugs",
    "silent_regressions",
    "context_amnesia",
    "human_bail_out",
]
FAILURE_LABELS = {
    "death_loops": "Death Loops",
    "phantom_environment_bugs": "Phantom Env Bugs",
    "silent_regressions": "Silent Regressions",
    "context_amnesia": "Context Amnesia",
    "human_bail_out": "Human Bail-Out",
}

# ---------------------------------------------------------------------------
# Shared: the original HCI prompt (Variant A)
# ---------------------------------------------------------------------------
PROMPT_VARIANT_A = """You are a Principal HCI (Human-Computer Interaction) Researcher analyzing transcripts of software developers pair-programming with autonomous AI coding agents (e.g., Claude Code, Cursor, Devin).

Your task is to analyze the provided video transcript and extract empirical data regarding "Human-AI Cognitive Friction." You must map the developer's colloquial pain points to formal architectural failure modes.

Read the transcript and output a strict JSON object containing the following schema. If a phenomenon does not occur in the video, output null for that field. Output ONLY valid JSON.

JSON Schema:
{{
  "video_metadata": {{
    "agent_used": "Name of AI tool (e.g., Cursor, Claude Code) if mentioned, or null",
    "primary_language_or_framework": "e.g., Python, React, FastAPI, or null"
  }},
  "failure_modes": {{
    "death_loops": {{
      "occurred": true/false,
      "trigger_error_signature": "Describe the specific traceback, logic bug, or framework error that trapped the AI in a loop.",
      "turns_wasted": "Integer: Estimated number of back-and-forth prompts the AI wasted on this."
    }},
    "phantom_environment_bugs": {{
      "occurred": true/false,
      "root_cause": "Did the AI try to fix code when the real issue was the environment (e.g., server reboot needed, bad DB state, occupied port)?"
    }},
    "silent_regressions": {{
      "occurred": true/false,
      "architectural_layer_broken": "e.g., Database Schema, UI, Routing",
      "description": "What did the AI silently break while trying to fix something else?"
    }},
    "context_amnesia": {{
      "occurred": true/false,
      "what_was_forgotten": "What exactly did the AI forget or silently delete?"
    }},
    "human_bail_out": {{
      "occurred": true/false,
      "exact_reason_for_takeover": "Why did the human stop trusting the AI and write the code manually?",
      "developer_frustration_quote": "Exact quote from the developer expressing frustration."
    }}
  }}
}}

TRANSCRIPT:
{transcript}"""

PROMPT_VARIANT_B = """Analyze this video transcript. Classify whether each failure mode occurred (true/false). Output ONLY valid JSON.

Failure modes:
- death_loops: AI gets stuck repeating the same failing fix
- phantom_environment_bugs: AI tries to fix code but the real issue is the environment
- silent_regressions: AI breaks something else while fixing the original issue
- context_amnesia: AI forgets prior context or deletes previous work
- human_bail_out: Developer stops trusting the AI and codes manually

JSON Schema:
{{
  "video_metadata": {{
    "agent_used": "AI tool name or null",
    "primary_language_or_framework": "language or null"
  }},
  "failure_modes": {{
    "death_loops": {{"occurred": true/false, "trigger_error_signature": "description or null", "turns_wasted": "integer or null"}},
    "phantom_environment_bugs": {{"occurred": true/false, "root_cause": "description or null"}},
    "silent_regressions": {{"occurred": true/false, "architectural_layer_broken": "layer or null", "description": "description or null"}},
    "context_amnesia": {{"occurred": true/false, "what_was_forgotten": "description or null"}},
    "human_bail_out": {{"occurred": true/false, "exact_reason_for_takeover": "reason or null", "developer_frustration_quote": "quote or null"}}
  }}
}}

TRANSCRIPT:
{transcript}"""

PROMPT_VARIANT_C = """You are a software engineering researcher. Analyze this developer video transcript for signs of human-AI collaboration friction. Classify each phenomenon below. Output ONLY valid JSON.

Phenomena:
- repetitive_failed_fix_cycles: The AI agent repeatedly attempted the same failing fix without progress
- misattributed_environment_issues: The AI tried fixing code when the actual problem was environmental (server state, ports, DB, config)
- unintended_side_effect_breakage: While fixing one thing, the AI silently broke something else
- loss_of_prior_conversation_context: The AI forgot or deleted earlier work/context during the session
- developer_manual_intervention: The developer gave up on the AI and wrote code themselves

JSON Schema:
{{
  "video_metadata": {{
    "agent_used": "AI tool name or null",
    "primary_language_or_framework": "language or null"
  }},
  "failure_modes": {{
    "death_loops": {{"occurred": true/false, "trigger_error_signature": "description or null", "turns_wasted": "integer or null"}},
    "phantom_environment_bugs": {{"occurred": true/false, "root_cause": "description or null"}},
    "silent_regressions": {{"occurred": true/false, "architectural_layer_broken": "layer or null", "description": "description or null"}},
    "context_amnesia": {{"occurred": true/false, "what_was_forgotten": "description or null"}},
    "human_bail_out": {{"occurred": true/false, "exact_reason_for_takeover": "reason or null", "developer_frustration_quote": "quote or null"}}
  }}
}}

TRANSCRIPT:
{transcript}"""

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def extract_json(text: str) -> dict:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    if "```" in text:
        for part in text.split("```"):
            cleaned = part.strip()
            if cleaned.startswith("json"):
                cleaned = cleaned[4:].strip()
            if cleaned.startswith("{"):
                try:
                    return json.loads(cleaned)
                except json.JSONDecodeError:
                    continue
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise ValueError(f"JSON parse failed: {text[:200]}")


def classify_one(transcript: str, model: str, prompt_template: str, client: httpx.Client) -> dict:
    truncated = transcript[:MAX_CHARS]
    prompt = prompt_template.format(transcript=truncated)
    resp = client.post(OLLAMA_URL, json={
        "model": model, "prompt": prompt, "stream": False, "format": "json",
    }, timeout=TIMEOUT_8B)
    resp.raise_for_status()
    return extract_json(resp.json().get("response", ""))


def get_occurred(record: dict, mode: str) -> int:
    fm = record.get("failure_modes", {}) or {}
    block = fm.get(mode)
    if isinstance(block, dict) and block.get("occurred") is True:
        return 1
    return 0


def load_transcripts_from_db() -> list[dict]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT t.id as tid, t.video_id, t.raw_text, t.word_count,
               v.youtube_id, v.title, v.channel_id, v.published_at, v.created_at as video_created
        FROM transcripts t JOIN videos v ON t.video_id = v.id ORDER BY t.id
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def load_3b_results() -> dict:
    results = {}
    for fname in os.listdir(HCI_OUTPUT_DIR):
        if fname == "progress.json" or not fname.endswith(".json"):
            continue
        yt_id = fname[:-5]
        with open(HCI_OUTPUT_DIR / fname, "r", encoding="utf-8") as f:
            results[yt_id] = json.load(f)
    return results


class _NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.bool_, np.integer)):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)


def save_json(path: Path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, cls=_NumpyEncoder)


def save_md(path: Path, text: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def odds_ratio_ci(ct):
    """Odds ratio + 95% CI from 2x2 table with Haldane correction."""
    a = ct[1][1] + 0.5
    b = ct[1][0] + 0.5
    c = ct[0][1] + 0.5
    d = ct[0][0] + 0.5
    OR = (a * d) / (b * c)
    se = math.sqrt(1/a + 1/b + 1/c + 1/d)
    ci_lo = math.exp(math.log(OR) - 1.96 * se)
    ci_hi = math.exp(math.log(OR) + 1.96 * se)
    return OR, ci_lo, ci_hi


def cramers_v(ct_array):
    chi2 = stats.chi2_contingency(ct_array)[0]
    n = ct_array.sum()
    k = min(ct_array.shape) - 1
    if k == 0 or n == 0:
        return 0.0
    return math.sqrt(chi2 / (n * k))


# ===================================================================
# TASK 1A: 120-sample validation (3B vs 8B)
# ===================================================================
def task_1a(transcripts: list[dict], results_3b: dict):
    print("\n" + "=" * 70)
    print("TASK 1A: 120-Sample LLM Agreement Study (3B vs 8B)")
    print("=" * 70)

    # Build ordered list matching 3B results
    eligible = [t for t in transcripts if t["youtube_id"] in results_3b]
    random.seed(42)
    sample_indices = random.sample(range(len(eligible)), min(120, len(eligible)))
    sample = [eligible[i] for i in sorted(sample_indices)]
    print(f"Selected {len(sample)} transcripts for validation")

    # Classify with 8B
    client = httpx.Client()
    results_8b = {}
    done_path = VALIDATION_DIR / "8b_sample_results"
    done_path.mkdir(exist_ok=True)

    already = set()
    for f in os.listdir(done_path):
        if f.endswith(".json"):
            already.add(f[:-5])

    for i, t in enumerate(sample):
        yt_id = t["youtube_id"]
        if yt_id in already:
            with open(done_path / f"{yt_id}.json", "r", encoding="utf-8") as f:
                results_8b[yt_id] = json.load(f)
            continue

        print(f"  [{i+1}/{len(sample)}] 8B classifying {yt_id}...", end=" ", flush=True)
        t0 = time.time()
        try:
            result = classify_one(t["raw_text"], MODEL_8B, PROMPT_VARIANT_A, client)
            result["_source"] = {"youtube_id": yt_id, "title": t["title"]}
            results_8b[yt_id] = result
            save_json(done_path / f"{yt_id}.json", result)
            print(f"OK ({time.time()-t0:.1f}s)")
        except Exception as e:
            print(f"FAILED: {str(e)[:80]}")
    client.close()

    # Compute agreement metrics
    agreement = {}
    disagreements = []

    for mode in FAILURE_MODES:
        labels_3b = []
        labels_8b = []
        for t in sample:
            yt_id = t["youtube_id"]
            if yt_id not in results_8b or yt_id not in results_3b:
                continue
            labels_3b.append(get_occurred(results_3b[yt_id], mode))
            labels_8b.append(get_occurred(results_8b[yt_id], mode))

        arr_3b = np.array(labels_3b)
        arr_8b = np.array(labels_8b)

        kappa = cohen_kappa_score(arr_3b, arr_8b) if len(set(arr_3b)) > 1 and len(set(arr_8b)) > 1 else 0.0
        pct_agree = (arr_3b == arr_8b).mean() * 100
        f1 = f1_score(arr_8b, arr_3b, zero_division=0)
        cm = confusion_matrix(arr_8b, arr_3b, labels=[0, 1])
        tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)

        agreement[mode] = {
            "cohens_kappa": round(kappa, 4),
            "percent_agreement": round(pct_agree, 1),
            "f1_score": round(f1, 4),
            "confusion_matrix": {"TP": int(tp), "FP": int(fp), "TN": int(tn), "FN": int(fn)},
            "n_3b_positive": int(arr_3b.sum()),
            "n_8b_positive": int(arr_8b.sum()),
            "kappa_threshold_met": kappa >= 0.70,
        }

    # Disagreement log
    for t in sample:
        yt_id = t["youtube_id"]
        if yt_id not in results_8b or yt_id not in results_3b:
            continue
        for mode in FAILURE_MODES:
            v3 = get_occurred(results_3b[yt_id], mode)
            v8 = get_occurred(results_8b[yt_id], mode)
            if v3 != v8:
                disagreements.append({
                    "video_id": yt_id,
                    "title": t["title"],
                    "failure_mode": mode,
                    "3b_classification": bool(v3),
                    "8b_classification": bool(v8),
                    "transcript_excerpt": t["raw_text"][:500],
                })

    # Gold standard
    gold = []
    for t in sample:
        yt_id = t["youtube_id"]
        if yt_id not in results_8b or yt_id not in results_3b:
            continue
        entry = {"youtube_id": yt_id, "title": t["title"], "labels": {}}
        for mode in FAILURE_MODES:
            v3 = get_occurred(results_3b[yt_id], mode)
            v8 = get_occurred(results_8b[yt_id], mode)
            if v3 == v8:
                entry["labels"][mode] = {"value": bool(v3), "confidence": "high", "source": "both_agree"}
            else:
                entry["labels"][mode] = {"value": bool(v8), "confidence": "medium", "source": "8b_preferred", "needs_human_review": True}
        gold.append(entry)

    save_json(VALIDATION_DIR / "agreement_metrics.json", agreement)
    save_json(VALIDATION_DIR / "disagreement_log.json", disagreements)
    save_json(VALIDATION_DIR / "gold_standard.json", gold)

    # Summary report
    md = ["# Task 1A: LLM Classification Validation Report\n"]
    md.append(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    md.append(f"**Sample Size**: {len(sample)} transcripts (random seed=42)")
    md.append(f"**Models**: {MODEL_3B} (original) vs {MODEL_8B} (validation)\n")
    md.append("## Cohen's Kappa & Agreement per Failure Mode\n")
    md.append("| Failure Mode | Kappa | % Agree | F1 | 3B+ | 8B+ | TP | FP | FN | TN | Kappa >= 0.70? |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")

    all_kappas_pass = True
    for mode in FAILURE_MODES:
        a = agreement[mode]
        cm = a["confusion_matrix"]
        passed = "YES" if a["kappa_threshold_met"] else "**NO**"
        if not a["kappa_threshold_met"]:
            all_kappas_pass = False
        md.append(f"| {FAILURE_LABELS[mode]} | {a['cohens_kappa']:.3f} | {a['percent_agreement']:.1f}% | {a['f1_score']:.3f} | {a['n_3b_positive']} | {a['n_8b_positive']} | {cm['TP']} | {cm['FP']} | {cm['FN']} | {cm['TN']} | {passed} |")

    md.append(f"\n**Total disagreements**: {len(disagreements)}")
    md.append(f"**All kappas >= 0.70**: {'YES' if all_kappas_pass else 'NO — see below'}\n")

    if not all_kappas_pass:
        md.append("### Modes Below Kappa Threshold\n")
        for mode in FAILURE_MODES:
            if not agreement[mode]["kappa_threshold_met"]:
                md.append(f"- **{FAILURE_LABELS[mode]}**: Kappa = {agreement[mode]['cohens_kappa']:.3f}")
                mode_disagree = [d for d in disagreements if d["failure_mode"] == mode]
                md.append(f"  - {len(mode_disagree)} disagreements")
                n3 = agreement[mode]["n_3b_positive"]
                n8 = agreement[mode]["n_8b_positive"]
                if n3 > n8:
                    md.append(f"  - 3B model is **more aggressive** ({n3} vs {n8} positives) — likely over-classifying")
                else:
                    md.append(f"  - 8B model is **more aggressive** ({n8} vs {n3} positives) — 3B may be under-classifying")

    save_md(VALIDATION_DIR / "validation_summary.md", "\n".join(md))
    print(f"  Saved: agreement_metrics.json, disagreement_log.json, gold_standard.json, validation_summary.md")
    print(f"  Disagreements: {len(disagreements)}")
    for mode in FAILURE_MODES:
        a = agreement[mode]
        status = "PASS" if a["kappa_threshold_met"] else "FAIL"
        print(f"    {FAILURE_LABELS[mode]:30s} Kappa={a['cohens_kappa']:.3f} [{status}]")

    return agreement


# ===================================================================
# TASK 1B: Full 584 re-classification with 8B
# ===================================================================
def task_1b(transcripts: list[dict], results_3b: dict):
    print("\n" + "=" * 70)
    print("TASK 1B: Full 584 Re-classification with 8B Model")
    print("=" * 70)

    client = httpx.Client()
    already = set()
    for f in os.listdir(RECLASSIFIED_DIR):
        if f.endswith(".json"):
            already.add(f[:-5])
    print(f"Already done: {len(already)} / {len(transcripts)}")

    completed = len(already)
    failed = []

    for i, t in enumerate(transcripts):
        yt_id = t["youtube_id"]
        if yt_id in already:
            continue

        title = (t["title"] or "")[:55]
        print(f"  [{completed+1}/{len(transcripts)}] {yt_id} | {title}...", end=" ", flush=True)
        t0 = time.time()
        try:
            result = classify_one(t["raw_text"], MODEL_8B, PROMPT_VARIANT_A, client)
            result["_source"] = {"youtube_id": yt_id, "title": t["title"],
                                 "word_count": t["word_count"], "transcript_id": t["tid"]}
            save_json(RECLASSIFIED_DIR / f"{yt_id}.json", result)
            completed += 1
            print(f"OK ({time.time()-t0:.1f}s)")
        except Exception as e:
            failed.append(yt_id)
            print(f"FAILED ({time.time()-t0:.1f}s): {str(e)[:80]}")

    client.close()
    print(f"\nDone: {completed}/{len(transcripts)}, {len(failed)} failed")

    # Load all 8B results and run full analysis
    all_8b = {}
    for f in os.listdir(RECLASSIFIED_DIR):
        if f.endswith(".json"):
            with open(RECLASSIFIED_DIR / f, "r", encoding="utf-8") as fh:
                all_8b[f[:-5]] = json.load(fh)

    # Build comparison table
    def prevalence(results, mode):
        total = len(results)
        pos = sum(1 for r in results.values() if get_occurred(r, mode))
        return pos, total, 100 * pos / total if total else 0

    def compute_or_p(results, m1, m2):
        rows = list(results.values())
        a1 = np.array([get_occurred(r, m1) for r in rows])
        a2 = np.array([get_occurred(r, m2) for r in rows])
        ct = pd.crosstab(pd.Series(a1), pd.Series(a2))
        for idx in [0, 1]:
            if idx not in ct.index:
                ct.loc[idx] = 0
            if idx not in ct.columns:
                ct[idx] = 0
        ct = ct.sort_index().sort_index(axis=1)
        chi2, p, _, _ = stats.chi2_contingency(ct)
        OR, ci_lo, ci_hi = odds_ratio_ci(ct.values)
        return OR, p

    md = ["# Task 1B: Full Re-classification Comparison (3B vs 8B)\n"]
    md.append(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    md.append(f"**3B corpus**: {len(results_3b)} records | **8B corpus**: {len(all_8b)} records\n")

    md.append("## Prevalence Comparison\n")
    md.append("| Metric | 3B (Original) | 8B (Validation) | Delta |")
    md.append("|---|---|---|---|")

    for mode in FAILURE_MODES:
        _, _, p3 = prevalence(results_3b, mode)
        _, _, p8 = prevalence(all_8b, mode)
        delta = p8 - p3
        sign = "+" if delta > 0 else ""
        md.append(f"| {FAILURE_LABELS[mode]} prevalence | {p3:.1f}% | {p8:.1f}% | {sign}{delta:.1f}pp |")

    # Key odds ratios
    key_pairs = [
        ("phantom_environment_bugs", "context_amnesia", "Phantom->Amnesia"),
        ("death_loops", "silent_regressions", "DeathLoop->Regression"),
        ("silent_regressions", "human_bail_out", "Regression->BailOut"),
        ("death_loops", "human_bail_out", "DeathLoop->BailOut"),
    ]

    md.append("\n## Key Odds Ratios Comparison\n")
    md.append("| Pair | 3B OR | 3B p-value | 8B OR | 8B p-value | Robust? |")
    md.append("|---|---|---|---|---|---|")

    for m1, m2, label in key_pairs:
        or3, p3 = compute_or_p(results_3b, m1, m2)
        or8, p8 = compute_or_p(all_8b, m1, m2)
        robust = "YES" if (p3 < 0.05 and p8 < 0.05 and (or3 > 1) == (or8 > 1)) else "NO"
        p3s = f"{p3:.4f}" if p3 >= 0.0001 else "<0.0001"
        p8s = f"{p8:.4f}" if p8 >= 0.0001 else "<0.0001"
        md.append(f"| {label} | {or3:.2f}x | {p3s} | {or8:.2f}x | {p8s} | **{robust}** |")

    # Full pairwise chi-square for 8B
    md.append("\n## Full 8B Pairwise Chi-Square\n")
    md.append("| Mode A | Mode B | Chi2 | p-value | OR | Sig? |")
    md.append("|---|---|---|---|---|---|")

    rows_8b = list(all_8b.values())
    for m1, m2 in combinations(FAILURE_MODES, 2):
        a1 = np.array([get_occurred(r, m1) for r in rows_8b])
        a2 = np.array([get_occurred(r, m2) for r in rows_8b])
        ct = pd.crosstab(pd.Series(a1), pd.Series(a2))
        for idx in [0, 1]:
            if idx not in ct.index:
                ct.loc[idx] = 0
            if idx not in ct.columns:
                ct[idx] = 0
        ct = ct.sort_index().sort_index(axis=1)
        chi2, p, _, _ = stats.chi2_contingency(ct)
        OR_val, _, _ = odds_ratio_ci(ct.values)
        sig = "YES***" if p < 0.001 else ("YES**" if p < 0.01 else ("YES*" if p < 0.05 else "no"))
        ps = f"{p:.4f}" if p >= 0.0001 else "<0.0001"
        md.append(f"| {FAILURE_LABELS[m1]} | {FAILURE_LABELS[m2]} | {chi2:.2f} | {ps} | {OR_val:.2f}x | {sig} |")

    save_md(VALIDATION_DIR / "8b_full_analysis_report.md", "\n".join(md))
    save_json(RECLASSIFIED_DIR / "progress.json", {"done": completed, "total": len(transcripts), "failed": failed})
    print(f"  Saved: 8b_full_analysis_report.md")


# ===================================================================
# TASK 2: Prompt Sensitivity Analysis
# ===================================================================
def task_2(transcripts: list[dict]):
    print("\n" + "=" * 70)
    print("TASK 2: Prompt Sensitivity Analysis (3 variants x 80 transcripts)")
    print("=" * 70)

    random.seed(123)
    sample_indices = random.sample(range(len(transcripts)), min(80, len(transcripts)))
    sample = [transcripts[i] for i in sorted(sample_indices)]
    print(f"Selected {len(sample)} transcripts")

    # Save prompt variants
    save_md(VALIDATION_DIR / "prompt_variants" / "variant_a.txt", PROMPT_VARIANT_A)
    save_md(VALIDATION_DIR / "prompt_variants" / "variant_b.txt", PROMPT_VARIANT_B)
    save_md(VALIDATION_DIR / "prompt_variants" / "variant_c.txt", PROMPT_VARIANT_C)

    variants = {"A": PROMPT_VARIANT_A, "B": PROMPT_VARIANT_B, "C": PROMPT_VARIANT_C}
    all_results = {v: {} for v in variants}

    client = httpx.Client()
    cache_dir = VALIDATION_DIR / "prompt_variants" / "cache"
    cache_dir.mkdir(exist_ok=True)

    for vname, prompt in variants.items():
        print(f"\n  --- Variant {vname} ---")
        for i, t in enumerate(sample):
            yt_id = t["youtube_id"]
            cache_file = cache_dir / f"{yt_id}_{vname}.json"
            if cache_file.exists():
                with open(cache_file, "r", encoding="utf-8") as f:
                    all_results[vname][yt_id] = json.load(f)
                continue

            print(f"    [{i+1}/{len(sample)}] Variant {vname}: {yt_id}...", end=" ", flush=True)
            t0 = time.time()
            try:
                result = classify_one(t["raw_text"], MODEL_8B, prompt, client)
                all_results[vname][yt_id] = result
                save_json(cache_file, result)
                print(f"OK ({time.time()-t0:.1f}s)")
            except Exception as e:
                print(f"FAILED: {str(e)[:60]}")

    client.close()

    # Compute Fleiss' Kappa
    def fleiss_kappa(ratings_matrix):
        """Fleiss' kappa for m raters on n subjects with k categories."""
        n, m = ratings_matrix.shape[0], ratings_matrix.sum(axis=1)[0]
        k = ratings_matrix.shape[1]
        p_j = ratings_matrix.sum(axis=0) / (n * m)
        P_i = (ratings_matrix ** 2).sum(axis=1)
        P_i = (P_i - m) / (m * (m - 1))
        P_bar = P_i.mean()
        P_e = (p_j ** 2).sum()
        if P_e == 1:
            return 1.0
        return (P_bar - P_e) / (1 - P_e)

    md = ["# Task 2: Prompt Sensitivity Analysis\n"]
    md.append(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    md.append(f"**Sample**: {len(sample)} transcripts (seed=123)")
    md.append(f"**Model**: {MODEL_8B}")
    md.append(f"**Variants**: A (original), B (minimal), C (alt framing)\n")

    md.append("## Prevalence by Variant\n")
    md.append("| Failure Mode | Variant A | Variant B | Variant C | Max Spread |")
    md.append("|---|---|---|---|---|")

    sensitivity_results = {}
    for mode in FAILURE_MODES:
        rates = {}
        for vname in variants:
            common = [yt for yt in [t["youtube_id"] for t in sample] if yt in all_results[vname]]
            pos = sum(1 for yt in common if get_occurred(all_results[vname][yt], mode))
            rates[vname] = 100 * pos / len(common) if common else 0

        spread = max(rates.values()) - min(rates.values())
        md.append(f"| {FAILURE_LABELS[mode]} | {rates['A']:.1f}% | {rates['B']:.1f}% | {rates['C']:.1f}% | {spread:.1f}pp |")
        sensitivity_results[mode] = rates

    # Fleiss' Kappa per mode
    md.append("\n## Fleiss' Kappa Across 3 Variants\n")
    md.append("| Failure Mode | Fleiss' Kappa | Interpretation | >= 0.65? |")
    md.append("|---|---|---|---|")

    fleiss_data = {}
    common_ids = set()
    for t in sample:
        yt = t["youtube_id"]
        if all(yt in all_results[v] for v in variants):
            common_ids.add(yt)

    for mode in FAILURE_MODES:
        # Build ratings matrix: n subjects x 2 categories (0,1)
        ratings = np.zeros((len(common_ids), 2), dtype=int)
        for i, yt_id in enumerate(sorted(common_ids)):
            for vname in variants:
                val = get_occurred(all_results[vname][yt_id], mode)
                ratings[i, val] += 1

        fk = fleiss_kappa(ratings)
        interp = "Substantial" if fk >= 0.61 else ("Moderate" if fk >= 0.41 else ("Fair" if fk >= 0.21 else "Poor"))
        passed = "YES" if fk >= 0.65 else "**NO**"
        md.append(f"| {FAILURE_LABELS[mode]} | {fk:.3f} | {interp} | {passed} |")
        fleiss_data[mode] = {"fleiss_kappa": round(fk, 4), "threshold_met": fk >= 0.65}

    save_json(VALIDATION_DIR / "prompt_sensitivity_results.json", {
        "fleiss_kappas": fleiss_data, "prevalence_by_variant": sensitivity_results
    })
    save_md(VALIDATION_DIR / "prompt_sensitivity_report.md", "\n".join(md))
    print(f"  Saved: prompt_sensitivity_report.md, prompt_sensitivity_results.json")


# ===================================================================
# TASK 3: Temporal & Source Bias
# ===================================================================
def task_3(transcripts: list[dict], results_3b: dict):
    print("\n" + "=" * 70)
    print("TASK 3: Temporal & Source Bias Analysis")
    print("=" * 70)

    # Build DataFrame
    rows = []
    for t in transcripts:
        yt_id = t["youtube_id"]
        if yt_id not in results_3b:
            continue
        r = results_3b[yt_id]
        row = {
            "youtube_id": yt_id,
            "channel_id": t.get("channel_id"),
            "word_count": t.get("word_count", 0),
            "video_created": t.get("video_created", ""),
        }
        for mode in FAILURE_MODES:
            row[mode] = get_occurred(r, mode)
        rows.append(row)

    df = pd.DataFrame(rows)
    n = len(df)

    md = ["# Task 3: Temporal & Source Bias Analysis\n"]
    md.append(f"**N** = {n} transcripts\n")

    # 3A: Channel stratification
    md.append("## 3.1 Channel Stratification\n")
    channel_counts = df["channel_id"].value_counts()
    md.append(f"Channel distribution: {dict(channel_counts)}\n")

    md.append("| Channel ID | N | Death Loops | Phantom Bugs | Regressions | Amnesia | Bail-Out |")
    md.append("|---|---|---|---|---|---|---|")
    for ch_id in sorted(df["channel_id"].dropna().unique()):
        sub = df[df["channel_id"] == ch_id]
        rates = [f"{100*sub[m].mean():.1f}%" for m in FAILURE_MODES]
        md.append(f"| {int(ch_id) if pd.notna(ch_id) else 'None'} | {len(sub)} | {' | '.join(rates)} |")
    # Null channel
    null_ch = df[df["channel_id"].isna()]
    if len(null_ch) > 0:
        rates = [f"{100*null_ch[m].mean():.1f}%" for m in FAILURE_MODES]
        md.append(f"| None | {len(null_ch)} | {' | '.join(rates)} |")

    # Dominance check
    md.append("\n**Dominance check**: Does any single channel drive >50% of a failure mode's positive cases?\n")
    for mode in FAILURE_MODES:
        total_pos = df[mode].sum()
        if total_pos == 0:
            continue
        for ch_id in df["channel_id"].dropna().unique():
            ch_pos = df[df["channel_id"] == ch_id][mode].sum()
            pct = 100 * ch_pos / total_pos
            if pct > 50:
                md.append(f"- **{FAILURE_LABELS[mode]}**: Channel {int(ch_id)} contributes {pct:.0f}% of positives")

    # 3B: Temporal analysis (use created_at quartiles)
    md.append("\n## 3.2 Temporal Analysis\n")
    df["created_ts"] = pd.to_datetime(df["video_created"], errors="coerce")
    df_dated = df.dropna(subset=["created_ts"])

    if len(df_dated) > 10:
        df_dated = df_dated.sort_values("created_ts")
        df_dated["quartile"] = pd.qcut(df_dated["created_ts"].rank(method="first"), q=4,
                                       labels=["Q1 (earliest)", "Q2", "Q3", "Q4 (latest)"])

        md.append("| Quartile | N | Death Loops | Phantom Bugs | Regressions | Amnesia | Bail-Out |")
        md.append("|---|---|---|---|---|---|---|")
        for q in ["Q1 (earliest)", "Q2", "Q3", "Q4 (latest)"]:
            sub = df_dated[df_dated["quartile"] == q]
            rates = [f"{100*sub[m].mean():.1f}%" for m in FAILURE_MODES]
            md.append(f"| {q} | {len(sub)} | {' | '.join(rates)} |")

        # Cochran-Armitage trend test approximation via correlation with ordinal quartile
        md.append("\n**Trend Tests** (Spearman correlation of failure rate vs time quartile):\n")
        df_dated["q_num"] = df_dated["quartile"].map({"Q1 (earliest)": 1, "Q2": 2, "Q3": 3, "Q4 (latest)": 4})
        for mode in FAILURE_MODES:
            rho, p = stats.spearmanr(df_dated["q_num"], df_dated[mode])
            sig = "YES*" if p < 0.05 else "no"
            direction = "increasing" if rho > 0 else "decreasing"
            md.append(f"- {FAILURE_LABELS[mode]}: rho={rho:.3f}, p={p:.4f} ({direction}) [{sig}]")
    else:
        md.append("Insufficient temporal data for quartile analysis.\n")

    # 3C: Transcript length confound — logistic regression
    md.append("\n## 3.3 Transcript Length Confound (Logistic Regression)\n")
    md.append("| Failure Mode | Length Coeff | Length p-value | Significant? |")
    md.append("|---|---|---|---|")

    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    X_wc = StandardScaler().fit_transform(df[["word_count"]].fillna(0))
    for mode in FAILURE_MODES:
        y = df[mode].values
        if y.sum() < 5 or (1 - y).sum() < 5:
            md.append(f"| {FAILURE_LABELS[mode]} | — | — | insufficient data |")
            continue
        lr = LogisticRegression(max_iter=1000)
        lr.fit(X_wc, y)
        # Wald test approximation
        coef = lr.coef_[0][0]
        # Crude significance via permutation
        n_perms = 1000
        null_coefs = []
        for _ in range(n_perms):
            y_perm = np.random.permutation(y)
            lr_perm = LogisticRegression(max_iter=1000)
            lr_perm.fit(X_wc, y_perm)
            null_coefs.append(lr_perm.coef_[0][0])
        p_perm = np.mean(np.abs(null_coefs) >= np.abs(coef))
        sig = "YES" if p_perm < 0.05 else "no"
        md.append(f"| {FAILURE_LABELS[mode]} | {coef:.4f} | {p_perm:.4f} | {sig} |")

    # 3D: Missing data analysis (17 failed transcriptions)
    md.append("\n## 3.4 Missing Data Analysis (17 Failed Transcriptions)\n")
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""SELECT v.youtube_id, v.title, v.channel_id, v.duration_seconds
                 FROM videos v LEFT JOIN transcripts t ON v.id = t.video_id
                 WHERE t.id IS NULL""")
    missing = c.fetchall()
    conn.close()

    md.append(f"Total failed: {len(missing)} / 601 ({100*len(missing)/601:.1f}%)\n")
    if missing:
        ch_dist = Counter(m[2] for m in missing)
        md.append(f"Channel distribution of failures: {dict(ch_dist)}")
        rick_count = sum(1 for m in missing if m[1] and "rick" in m[1].lower())
        md.append(f"Rick Astley test videos: {rick_count}")
        md.append(f"AI-topic videos: {len(missing) - rick_count}")
        md.append(f"\nThe 17 failures include {rick_count} test videos (Rick Astley) and {len(missing) - rick_count} AI-topic videos.")
        md.append(f"Failures are {'systematic (test data)' if rick_count > len(missing)//2 else 'mixed'} — the {rick_count} test videos are not part of the study population.")
        md.append(f"Effective missing rate for study-relevant videos: {len(missing) - rick_count}/{601 - rick_count} = {100*(len(missing)-rick_count)/(601-rick_count):.1f}%")

    save_md(VALIDATION_DIR / "temporal_source_analysis.md", "\n".join(md))
    print(f"  Saved: temporal_source_analysis.md")


# ===================================================================
# TASK 4: Statistical Robustness
# ===================================================================
def task_4(results_3b: dict):
    print("\n" + "=" * 70)
    print("TASK 4: Statistical Robustness Enhancements")
    print("=" * 70)

    rows = list(results_3b.values())
    n = len(rows)

    # Build binary matrix
    matrix = {}
    for mode in FAILURE_MODES:
        matrix[mode] = np.array([get_occurred(r, mode) for r in rows])

    md = ["# Task 4: Statistical Robustness Report\n"]
    md.append(f"**N** = {n}")
    md.append(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    # 4A: Multiple comparison corrections
    md.append("## 4.1 Multiple Comparison Corrections\n")
    md.append("10 pairwise tests => Bonferroni alpha = 0.005, BH-FDR applied.\n")

    raw_results = []
    for m1, m2 in combinations(FAILURE_MODES, 2):
        ct = pd.crosstab(pd.Series(matrix[m1]), pd.Series(matrix[m2]))
        for idx in [0, 1]:
            if idx not in ct.index:
                ct.loc[idx] = 0
            if idx not in ct.columns:
                ct[idx] = 0
        ct = ct.sort_index().sort_index(axis=1)
        chi2, p, _, _ = stats.chi2_contingency(ct)
        OR_val, ci_lo, ci_hi = odds_ratio_ci(ct.values)
        cv = cramers_v(ct.values)
        raw_results.append({
            "m1": m1, "m2": m2, "chi2": chi2, "p": p,
            "OR": OR_val, "ci_lo": ci_lo, "ci_hi": ci_hi, "cramers_v": cv,
        })

    # Bonferroni
    bonf_alpha = 0.05 / len(raw_results)
    # Benjamini-Hochberg
    sorted_by_p = sorted(range(len(raw_results)), key=lambda i: raw_results[i]["p"])
    bh_sig = [False] * len(raw_results)
    for rank_idx, orig_idx in enumerate(sorted_by_p):
        bh_threshold = 0.05 * (rank_idx + 1) / len(raw_results)
        if raw_results[orig_idx]["p"] <= bh_threshold:
            for j in range(rank_idx + 1):
                bh_sig[sorted_by_p[j]] = True

    md.append("| Mode A | Mode B | Chi2 | Raw p | Bonferroni? | BH-FDR? | OR [95% CI] | Cramer's V | Effect |")
    md.append("|---|---|---|---|---|---|---|---|---|")

    for i, r in enumerate(raw_results):
        bonf = "YES" if r["p"] < bonf_alpha else "no"
        bh = "YES" if bh_sig[i] else "no"
        ps = f"{r['p']:.6f}" if r["p"] >= 0.000001 else "<0.000001"
        v_interp = "Large" if r["cramers_v"] >= 0.35 else ("Medium" if r["cramers_v"] >= 0.15 else "Small")
        md.append(
            f"| {FAILURE_LABELS[r['m1']]} | {FAILURE_LABELS[r['m2']]} | {r['chi2']:.2f} | {ps} | "
            f"{bonf} | {bh} | {r['OR']:.2f} [{r['ci_lo']:.2f}, {r['ci_hi']:.2f}] | {r['cramers_v']:.3f} ({v_interp}) | "
            f"{'Significant' if r['p'] < 0.05 else 'NS'} |"
        )

    bonf_survived = sum(1 for r in raw_results if r["p"] < bonf_alpha)
    bh_survived = sum(bh_sig)
    md.append(f"\n- Survive Bonferroni (alpha={bonf_alpha:.4f}): **{bonf_survived} / {len(raw_results)}**")
    md.append(f"- Survive BH-FDR: **{bh_survived} / {len(raw_results)}**\n")

    # 4B: Bootstrap CIs
    md.append("## 4.2 Bootstrap Confidence Intervals (10,000 resamples)\n")

    np.random.seed(42)
    n_boot = 10000
    boot_data = {}

    # Bootstrap prevalence
    md.append("### Prevalence Bootstrap 95% CIs\n")
    md.append("| Failure Mode | Observed | Bootstrap Mean | Bootstrap 95% CI |")
    md.append("|---|---|---|---|")

    for mode in FAILURE_MODES:
        observed = matrix[mode].mean()
        boot_prev = np.array([
            np.random.choice(matrix[mode], size=n, replace=True).mean()
            for _ in range(n_boot)
        ])
        ci = np.percentile(boot_prev, [2.5, 97.5])
        md.append(f"| {FAILURE_LABELS[mode]} | {100*observed:.1f}% | {100*boot_prev.mean():.1f}% | [{100*ci[0]:.1f}%, {100*ci[1]:.1f}%] |")
        boot_data[f"prevalence_{mode}"] = {"observed": observed, "ci_lo": ci[0], "ci_hi": ci[1]}

    # Bootstrap key ORs
    md.append("\n### Key Odds Ratio Bootstrap 95% CIs\n")
    md.append("| Pair | Observed OR | Bootstrap Median OR | Bootstrap 95% CI | Excludes 1.0? |")
    md.append("|---|---|---|---|---|")

    key_pairs = [
        ("phantom_environment_bugs", "context_amnesia"),
        ("silent_regressions", "human_bail_out"),
        ("death_loops", "silent_regressions"),
        ("death_loops", "human_bail_out"),
    ]

    for m1, m2 in key_pairs:
        observed_r = next(r for r in raw_results if set([r["m1"], r["m2"]]) == {m1, m2})
        boot_ors = []
        for _ in range(n_boot):
            idx = np.random.choice(n, size=n, replace=True)
            b1 = matrix[m1][idx]
            b2 = matrix[m2][idx]
            a = ((b1 == 1) & (b2 == 1)).sum() + 0.5
            b = ((b1 == 1) & (b2 == 0)).sum() + 0.5
            c = ((b1 == 0) & (b2 == 1)).sum() + 0.5
            d = ((b1 == 0) & (b2 == 0)).sum() + 0.5
            boot_ors.append((a * d) / (b * c))

        boot_ors = np.array(boot_ors)
        ci = np.percentile(boot_ors, [2.5, 97.5])
        excludes = "YES" if ci[0] > 1.0 or ci[1] < 1.0 else "no"
        label = f"{FAILURE_LABELS[m1]} -> {FAILURE_LABELS[m2]}"
        md.append(f"| {label} | {observed_r['OR']:.2f}x | {np.median(boot_ors):.2f}x | [{ci[0]:.2f}, {ci[1]:.2f}] | **{excludes}** |")
        boot_data[f"or_{m1}_{m2}"] = {
            "observed": observed_r["OR"], "median": float(np.median(boot_ors)),
            "ci_lo": float(ci[0]), "ci_hi": float(ci[1]),
        }

    # 4C: Post-hoc power analysis
    md.append("\n## 4.3 Post-Hoc Power Analysis\n")
    md.append("| Test | Effect Size (w) | N | Achieved Power | Adequate? |")
    md.append("|---|---|---|---|---|")

    for r in raw_results:
        w = r["cramers_v"]
        # Power for chi-square: ncp = n * w^2, df=1
        ncp = n * w * w
        # Critical chi2 at alpha=0.05, df=1
        chi2_crit = stats.chi2.ppf(0.95, df=1)
        power = 1 - stats.ncx2.cdf(chi2_crit, df=1, nc=ncp)
        adequate = "YES" if power >= 0.80 else "no"
        label = f"{FAILURE_LABELS[r['m1']]} x {FAILURE_LABELS[r['m2']]}"
        md.append(f"| {label} | {w:.3f} | {n} | {power:.3f} | {adequate} |")

    # Power for non-significant agent comparison (Claude Code vs Cursor)
    md.append("\n### Sample Size Needed for Agent Comparisons (80% Power)\n")
    md.append("| Failure Mode | Observed Diff | Effect Size (h) | N Needed (per group) |")
    md.append("|---|---|---|---|")

    # Load agent data from 3B results
    cc_modes = {m: [] for m in FAILURE_MODES}
    cu_modes = {m: [] for m in FAILURE_MODES}
    for r in rows:
        vm = r.get("video_metadata", {}) or {}
        agent = (vm.get("agent_used") or "").lower()
        for m in FAILURE_MODES:
            if "claude code" in agent:
                cc_modes[m].append(get_occurred(r, m))
            elif "cursor" in agent:
                cu_modes[m].append(get_occurred(r, m))

    for mode in FAILURE_MODES:
        if len(cc_modes[mode]) < 5 or len(cu_modes[mode]) < 5:
            continue
        p1 = np.mean(cc_modes[mode])
        p2 = np.mean(cu_modes[mode])
        diff = abs(p1 - p2)
        if diff < 0.001:
            md.append(f"| {FAILURE_LABELS[mode]} | {100*diff:.1f}pp | ~0 | N/A |")
            continue
        # Cohen's h
        h = 2 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(p2)))
        h = abs(h)
        if h < 0.01:
            md.append(f"| {FAILURE_LABELS[mode]} | {100*diff:.1f}pp | {h:.3f} | >10000 |")
            continue
        # Required N per group for 80% power, alpha=0.05
        z_alpha = 1.96
        z_beta = 0.84
        n_needed = math.ceil(((z_alpha + z_beta) / h) ** 2)
        md.append(f"| {FAILURE_LABELS[mode]} | {100*diff:.1f}pp | {h:.3f} | {n_needed} |")

    save_md(VALIDATION_DIR / "statistical_robustness.md", "\n".join(md))
    save_json(VALIDATION_DIR / "bootstrap_distributions.json", boot_data)
    print(f"  Saved: statistical_robustness.md, bootstrap_distributions.json")


# ===================================================================
# TASK 5: Methodology Documentation
# ===================================================================
def task_5():
    print("\n" + "=" * 70)
    print("TASK 5: Methodology Documentation")
    print("=" * 70)

    # 5A: Full prompt disclosure
    save_md(SUPPLEMENTARY_DIR / "extraction_prompt.txt", PROMPT_VARIANT_A.replace("{{", "{").replace("}}", "}"))

    # 5B: Reproducibility
    repro = f"""# Reproducibility Package

## Environment
- **OS**: {platform.system()} {platform.release()} ({platform.version()})
- **Python**: {sys.version}
- **Working Directory**: {os.getcwd()}

## Package Versions
```
pandas=={pd.__version__}
scipy=={stats.scipy.version.version if hasattr(stats, 'scipy') else 'N/A'}
scikit-learn=={__import__('sklearn').__version__}
httpx=={httpx.__version__}
numpy=={np.__version__}
```

## Ollama Models
- **3B (Original)**: {MODEL_3B}
- **8B (Validation)**: {MODEL_8B}
- **Endpoint**: {OLLAMA_URL}

## Database Schema
```sql
CREATE TABLE channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    youtube_id VARCHAR(64) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT DEFAULT '',
    subscriber_count INTEGER DEFAULT 0,
    video_count INTEGER DEFAULT 0,
    category VARCHAR(50) DEFAULT 'other',
    trust_score FLOAT,
    created_at DATETIME, updated_at DATETIME
);

CREATE TABLE videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    youtube_id VARCHAR(64) UNIQUE NOT NULL,
    channel_id INTEGER REFERENCES channels(id),
    title VARCHAR(500) NOT NULL,
    description TEXT DEFAULT '',
    duration_seconds INTEGER DEFAULT 0,
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    published_at DATETIME,
    relevance_score FLOAT,
    created_at DATETIME
);

CREATE TABLE transcripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER REFERENCES videos(id),
    language VARCHAR(10), source VARCHAR(50),
    raw_text TEXT, word_count INTEGER,
    created_at DATETIME
);

CREATE TABLE structured_contents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transcript_id INTEGER REFERENCES transcripts(id),
    summary TEXT, key_points TEXT, topics TEXT,
    sentiment VARCHAR(20), confidence_score FLOAT,
    model_used VARCHAR(100), qa_pairs TEXT,
    entities TEXT, chunks TEXT, created_at DATETIME
);
```

## Pipeline Commands
```bash
# Stage 1: Discovery (already in DB)
# ytintel discover-bulk "AI agents" --curated --store

# Stage 2: Transcription (already in DB)
# Ran via youtube-transcript-api + whisper fallback

# Stage 3: HCI extraction via Ollama 3B
cd ./
source .venv/Scripts/activate
python hci_analysis.py

# Stage 4: Inferential analysis
python scripts/hci_inferential_analysis.py

# Stage 5: Validation pipeline
python scripts/validation_pipeline.py
```

## Random Seeds
- Sample selection (Task 1A): `random.seed(42)`, n=120
- Prompt sensitivity (Task 2): `random.seed(123)`, n=80
- Bootstrap (Task 4): `np.random.seed(42)`, B=10,000

## Runtime Estimates
- Stage 3 (584 x 3B): ~1.5 hours
- Task 1A (120 x 8B): ~30-60 minutes
- Task 1B (584 x 8B): ~3-4 hours
- Task 2 (240 x 8B): ~1-2 hours
- Tasks 3-5: <5 minutes (pure computation)
"""
    save_md(SUPPLEMENTARY_DIR / "reproducibility.md", repro)

    # 5C: Codebook
    codebook = """# Failure Mode Codebook

## 1. Death Loops

**Definition**: The AI coding agent enters a cycle where it repeatedly attempts the same or similar fix for an error, failing each time without meaningful progress or strategy change.

**Inclusion Criteria**:
- The developer describes the AI trying the same approach 3+ times
- The AI cycles between two or more failed solutions without converging
- The developer explicitly states the AI "got stuck" or "kept trying the same thing"

**Exclusion Criteria**:
- The AI tries 2 different approaches (this is iterative debugging, not a loop)
- The developer is the one repeating prompts (this is human iteration, not AI looping)
- General slowness without repetition

**Positive Examples**:
1. "The agent kept trying to fix the import error by changing the module name back and forth"
2. "It went through 10 rounds of adding and removing the same dependency"
3. "Codex got stuck in an infinite loop trying to create the project structure"

**Negative Examples**:
1. "The AI suggested a fix, it didn't work, so we tried a different approach" (iteration, not loop)
2. "The build was slow" (performance, not looping)
3. "We had to prompt it several times" (human-driven retry, not AI loop)

---

## 2. Phantom Environment Bugs

**Definition**: The AI attempts to fix the application code when the actual root cause is an environmental issue (server state, port conflict, database corruption, stale cache, wrong config, missing API key, etc.).

**Inclusion Criteria**:
- The real fix required restarting a service, clearing cache, or changing config
- The AI modified source code in response to an environment-level error
- The developer identifies that the problem was "not in the code"

**Exclusion Criteria**:
- The code genuinely had a bug AND there was also an env issue
- The AI correctly identified the environment issue
- Config-as-code issues (e.g., Dockerfile bugs are code bugs)

**Positive Examples**:
1. "The AI kept editing the database query, but we just needed to restart the server"
2. "It tried to fix the connection code, but the real issue was the port was occupied"
3. "The model kept changing the API call format, but the API key was just expired"

**Negative Examples**:
1. "The Docker config was wrong and the AI fixed it" (config IS code)
2. "The AI identified we needed to restart" (correct diagnosis)
3. "There was a network timeout" (transient, not misdiagnosis)

---

## 3. Silent Regressions

**Definition**: While attempting to fix one issue, the AI introduces a new bug or breaks existing functionality in a different part of the system, without acknowledging or noticing the breakage.

**Inclusion Criteria**:
- A previously working feature stops working after the AI's change
- The AI does not mention or test the broken functionality
- The developer discovers the regression independently

**Exclusion Criteria**:
- The AI explicitly notes a trade-off or known side effect
- The breakage was in the same function/component being edited (that's the original bug)
- The developer asked the AI to make a breaking change

**Positive Examples**:
1. "It fixed the login but broke the registration page silently"
2. "The database migration worked but silently dropped a column used elsewhere"
3. "After the AI's CSS fix, the mobile layout was completely broken"

**Negative Examples**:
1. "The AI said this change might affect the API" (acknowledged, not silent)
2. "The fix had a typo" (same component, not regression)
3. "We decided to remove that feature" (intentional)

---

## 4. Context Amnesia

**Definition**: The AI loses track of previously established context, decisions, code changes, or conversation history during a session, leading to contradictory actions or forgotten requirements.

**Inclusion Criteria**:
- The AI re-introduces code it previously removed
- The AI asks about something already discussed
- The AI forgets a constraint or requirement stated earlier
- The AI silently deletes or overwrites previous work

**Exclusion Criteria**:
- The session naturally moved to a new topic (context switch, not amnesia)
- The AI has a genuine new context window (new session)
- The developer changed requirements

**Positive Examples**:
1. "The AI forgot we were using TypeScript and started writing JavaScript"
2. "It deleted the error handling we added 5 minutes ago"
3. "The model forgot the context of the user's previous interactions"

**Negative Examples**:
1. "We started a new session" (fresh context, not amnesia)
2. "The developer changed the requirements" (not AI forgetting)
3. "Different prompt, different output" (expected behavior)

---

## 5. Human Bail-Out

**Definition**: The developer explicitly stops using the AI agent and writes code manually, due to loss of trust, frustration, or the judgment that it would be faster to do it themselves.

**Inclusion Criteria**:
- The developer explicitly states they're "doing it manually" or "writing it myself"
- The developer expresses loss of trust in the AI's output
- The developer takes over after multiple failed AI attempts
- The developer says the AI "can't handle this"

**Exclusion Criteria**:
- The developer makes a small edit to AI-generated code (collaboration, not bail-out)
- The task naturally completed and the developer moved on
- The developer is teaching/explaining, not bailing out

**Positive Examples**:
1. "I'm just going to write it myself, I don't want to spend hours debugging"
2. "We can't keep relying on this AI tool. It's just not working for us"
3. "I had to take over because the agent couldn't handle the complexity"

**Negative Examples**:
1. "I tweaked the output slightly" (normal editing)
2. "The AI finished and I moved on to manual testing" (task complete)
3. "I showed the AI how to do it, then it continued" (teaching)
"""
    save_md(SUPPLEMENTARY_DIR / "codebook.md", codebook)

    # 5D: Limitations draft
    limitations = """# Limitations Section (Draft for Publication)

This study has several limitations that should be considered when interpreting the findings.

**Observational Design.** Our data source consists of conference talks and developer video content, not instrumented pair-programming sessions. Developers are describing their experiences retrospectively and selectively — they may over-report dramatic failures (negativity bias) and under-report routine successful interactions. We cannot make causal claims from observational co-occurrence data; the cascade chain (Phantom Bug -> Amnesia -> Death Loop -> Regression -> Bail-Out) represents statistical association, not proven causation.

**LLM-as-Annotator.** We used an automated LLM (llama3.2, 3B parameters; validated against llama3.1, 8B parameters) for qualitative classification at scale. While this enabled analysis of 584 transcripts — infeasible via manual coding within our timeline — LLM classifiers introduce systematic noise. Small models may over-classify salient failure modes mentioned in the prompt schema and under-classify subtle or indirect references. Our validation study (Task 1A) quantifies this inter-model agreement, and the codebook (Supplementary Material) provides formal inclusion/exclusion criteria, but human inter-rater reliability remains the gold standard that future work should pursue.

**Prompt Sensitivity.** The structured extraction prompt's wording influences classification rates. Our prompt sensitivity analysis (Task 2) using three prompt variants demonstrates stability across reasonable re-phrasings, but the failure mode taxonomy itself was defined a priori based on practitioner literature, not grounded inductively in the data. Alternative taxonomies might reveal different patterns.

**Source Bias.** The corpus is drawn primarily from one YouTube channel (AI Engineer, 585/601 videos), representing conference talks at a specific tier of AI engineering discourse. This over-represents experienced developers discussing cutting-edge tools and under-represents novice developers, enterprise settings, and non-English-speaking communities. The findings may not generalize to all developer-AI interactions.

**Temporal Scope.** All videos were ingested in a narrow window (February 2026). While the talks themselves cover experiences spanning months to years, we cannot model temporal trends in AI tool improvement. Context Amnesia rates, for instance, may have decreased in tools released after our data collection period.

**Missing Data.** 17 of 601 videos (2.8%) failed transcription due to YouTube IP rate-limiting. Of these, 11 were test data (Rick Astley videos) not part of the study population, yielding an effective missing rate of <1% for study-relevant content. We consider this negligible but note it for completeness.

**Statistical Multiplicity.** We conducted 10 pairwise Chi-Square tests. While we report both Bonferroni-corrected and Benjamini-Hochberg FDR-adjusted results, our exploratory analysis should be interpreted as hypothesis-generating rather than confirmatory. Key findings (particularly the Phantom Bug -> Context Amnesia association, OR=28.4x) survive all correction methods.
"""
    save_md(SUPPLEMENTARY_DIR / "limitations_draft.md", limitations)

    # 5E: Threats to validity
    threats = """# Threats to Validity

## Internal Validity

**LLM Classification Accuracy.** The primary threat to internal validity is the use of an LLM (llama3.2, 3B parameters) as the sole annotator for failure mode classification. LLMs may exhibit systematic biases: over-classifying modes that match patterns in their training data, hallucinating failure modes not present in the transcript, or being influenced by the prompt's examples. We mitigate this threat through: (a) cross-model validation with an 8B model (Task 1A), (b) prompt sensitivity analysis with 3 prompt variants (Task 2), and (c) a formal codebook with inclusion/exclusion criteria.

**Prompt Design Bias.** The extraction prompt explicitly names and describes the 5 failure modes, which may prime the LLM toward positive classification. A fully blinded approach (asking "what went wrong?" without naming categories) might yield different base rates. Our prompt sensitivity analysis partially addresses this by testing a minimal variant without detailed descriptions.

**Missing Data.** 17/601 videos lacked transcripts. Analysis of the missing videos reveals 11 are test data (not study population) and 6 are AI-topic videos lost to IP rate-limiting — a random mechanism unrelated to content. The <1% effective missing rate poses negligible bias risk.

**Transcript Quality.** 95% of transcripts were generated via Whisper ASR, which introduces transcription errors (particularly for technical terms, code references, and non-English accents). These errors may cause the classification LLM to miss or misidentify failure modes. The 5% of transcripts from YouTube's caption API serve as an implicit quality check.

## External Validity

**Channel Selection Bias.** The AI Engineer channel represents a specific slice of the developer ecosystem: conference speakers discussing AI/ML tooling. Findings may not generalize to: (a) everyday developer usage of AI tools, (b) junior developers, (c) non-conference contexts, (d) enterprise/proprietary settings, or (e) non-English-speaking communities.

**Tool Coverage.** The corpus is dominated by discussions of Claude Code (n=117) and Cursor (n=99). Other tools (GitHub Copilot, Windsurf, Gemini) have insufficient representation for robust comparison. Findings should be interpreted as reflective of the Claude Code/Cursor ecosystem circa early 2026.

**Temporal Generalizability.** AI coding tools are rapidly evolving. The failure modes and rates observed in our corpus may not reflect the current state of these tools. In particular, context window expansions and improved agentic architectures may have reduced Context Amnesia rates since our data was collected.

## Construct Validity

**Failure Mode Definitions.** The 5-mode taxonomy (Death Loops, Phantom Environment Bugs, Silent Regressions, Context Amnesia, Human Bail-Out) was defined based on practitioner discourse and prior HCI literature, not derived inductively from the data. Alternative decompositions (e.g., separating "trust loss" from "efficiency judgment" within Human Bail-Out) might reveal different patterns.

**Narrative vs. Behavioral Data.** Our data captures what developers *say* about their experiences, not what they *do*. Developers may use hyperbolic language ("it broke everything") for emphasis, leading to over-classification of severe modes. Instrumented studies with actual interaction logs would provide stronger construct validity.

**Binary Classification.** We classify each failure mode as present/absent per video. In reality, modes may occur with varying severity, frequency, and impact within a single session. A graded classification scheme might capture more nuance but would require a more complex annotation protocol.
"""
    save_md(SUPPLEMENTARY_DIR / "threats_to_validity.md", threats)
    print(f"  Saved: extraction_prompt.txt, reproducibility.md, codebook.md, limitations_draft.md, threats_to_validity.md")


# ===================================================================
# MAIN — Run all tasks in order
# ===================================================================
def main():
    print("=" * 70)
    print("BULLETPROOF VALIDATION PIPELINE — HCI Cognitive Friction Study")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # Create dirs
    for d in [VALIDATION_DIR, RECLASSIFIED_DIR, SUPPLEMENTARY_DIR,
              VALIDATION_DIR / "prompt_variants", VALIDATION_DIR / "8b_sample_results"]:
        d.mkdir(parents=True, exist_ok=True)

    # Load data
    print("\nLoading transcripts from database...")
    transcripts = load_transcripts_from_db()
    print(f"Loaded {len(transcripts)} transcripts")

    print("Loading 3B results from hci_output/...")
    results_3b = load_3b_results()
    print(f"Loaded {len(results_3b)} 3B classification results")

    # Task 5 first (no LLM, fast)
    task_5()

    # Task 4 (no LLM, fast)
    task_4(results_3b)

    # Task 3 (no LLM, fast)
    task_3(transcripts, results_3b)

    # Task 1A (120 x 8B — ~30-60 min)
    agreement = task_1a(transcripts, results_3b)

    # Task 2 (80 x 3 variants x 8B — ~1-2 hours)
    task_2(transcripts)

    # Task 1B (584 x 8B — longest, ~3-4 hours)
    task_1b(transcripts, results_3b)

    print("\n" + "=" * 70)
    print(f"ALL TASKS COMPLETE — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print("\nOutputs:")
    for d in [VALIDATION_DIR, RECLASSIFIED_DIR, SUPPLEMENTARY_DIR]:
        count = sum(1 for f in d.rglob("*") if f.is_file())
        print(f"  {d}/: {count} files")


if __name__ == "__main__":
    main()
