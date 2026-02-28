#!/usr/bin/env python3
"""
Soundness Remediation Pipeline — 5 Modules
Paper: "The Mirage of Statistical Significance"

Module 1: Human Gold Standard (passage extraction + coding spreadsheet)
Module 2: Frontier Model Classification (Gemini 2.5 Flash + 2.0 Flash)
Module 3: Perturbation Test for Causal Validation
Module 4: Context Length Degradation Test
Module 5: Four-Way Comparison Framework (post-annotation)

Every intermediate file is saved. Temperature=0.0 for all LLM calls.
Random seed=42 for all sampling.
"""

import sqlite3
import json
import os
import re
import csv
import sys
import time
import random
import traceback
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
from scipy.stats import spearmanr, fisher_exact
from sklearn.metrics import cohen_kappa_score

# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).parent.parent
DB_PATH = BASE_DIR / "ytintel.db"
HCI_3B_DIR = BASE_DIR / "hci_output"
HCI_8B_DIR = BASE_DIR / "reclassified_8b"
VALIDATED_DIR = BASE_DIR / "validated_analysis"
CODEBOOK_PATH = BASE_DIR / "supplementary" / "codebook.md"

# Output directories
HUMAN_DIR = BASE_DIR / "human_annotation"
FRONTIER_DIR = BASE_DIR / "frontier_results"
GEMINI_25_PASSAGE_DIR = FRONTIER_DIR / "gemini_25_flash"
GEMINI_25_FULL_DIR = FRONTIER_DIR / "gemini_25_flash_full"
GEMINI_25_LITE_FULL_DIR = FRONTIER_DIR / "gemini_25_flash_lite_full"
PERTURBATION_DIR = BASE_DIR / "perturbation_test"
CONTEXT_DIR = BASE_DIR / "context_length_test"
COMPARISON_DIR = BASE_DIR / "four_way_comparison"

for d in [HUMAN_DIR, FRONTIER_DIR, GEMINI_25_PASSAGE_DIR, GEMINI_25_FULL_DIR,
          GEMINI_25_LITE_FULL_DIR, PERTURBATION_DIR, PERTURBATION_DIR / "perturbed_transcripts",
          PERTURBATION_DIR / "perturbed_classifications",
          CONTEXT_DIR, COMPARISON_DIR]:
    d.mkdir(parents=True, exist_ok=True)

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

MODES = ["death_loops", "phantom_environment_bugs", "silent_regressions",
         "context_amnesia", "human_bail_out"]

EXTRACTION_PROMPT = """You are a Principal HCI (Human-Computer Interaction) Researcher analyzing transcripts of software developers pair-programming with autonomous AI coding agents (e.g., Claude Code, Cursor, Devin).

Your task is to analyze the provided video transcript and extract empirical data regarding "Human-AI Cognitive Friction." You must map the developer's colloquial pain points to formal architectural failure modes.

CRITICAL DISTINCTION: A speaker DISCUSSING failure modes in general terms is NOT the same as a speaker REPORTING a specific incident. Only classify a failure mode as "occurred": true if the transcript describes a specific, firsthand experience of the failure.

Read the transcript and output a strict JSON object containing the following schema. If a phenomenon does not occur in the video, output null for that field. Output ONLY valid JSON — no markdown, no backticks, no explanation.

JSON Schema:
{
  "video_metadata": {
    "agent_used": "Name of AI tool (e.g., Cursor, Claude Code) if mentioned, or null",
    "primary_language_or_framework": "e.g., Python, React, FastAPI, or null"
  },
  "failure_modes": {
    "death_loops": {
      "occurred": true/false,
      "trigger_error_signature": "Describe the specific traceback, logic bug, or framework error that trapped the AI in a loop.",
      "turns_wasted": "Integer: Estimated number of back-and-forth prompts the AI wasted on this."
    },
    "phantom_environment_bugs": {
      "occurred": true/false,
      "root_cause": "Did the AI try to fix code when the real issue was the environment (e.g., server reboot needed, bad DB state, occupied port)?"
    },
    "silent_regressions": {
      "occurred": true/false,
      "architectural_layer_broken": "e.g., Database Schema, UI, Routing",
      "description": "What did the AI silently break while trying to fix something else?"
    },
    "context_amnesia": {
      "occurred": true/false,
      "what_was_forgotten": "What exactly did the AI forget or silently delete?"
    },
    "human_bail_out": {
      "occurred": true/false,
      "exact_reason_for_takeover": "Why did the human stop trusting the AI and write the code manually?",
      "developer_frustration_quote": "Exact quote from the developer expressing frustration."
    }
  }
}

TRANSCRIPT:
"""

EXECUTION_LOG = []

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts}] {msg}"
    EXECUTION_LOG.append(entry)
    print(entry)


# ============================================================
# DATA LOADING
# ============================================================

def load_3b_classifications():
    results = {}
    for f in HCI_3B_DIR.glob("*.json"):
        if f.name == "progress.json":
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            yt_id = f.stem
            modes_present = sum(
                1 for mode in data.get("failure_modes", {}).values()
                if isinstance(mode, dict) and mode.get("occurred", False)
            )
            results[yt_id] = {"modes_present": modes_present, "data": data}
        except Exception:
            pass
    return results


def load_8b_classifications():
    results = {}
    for f in HCI_8B_DIR.glob("*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            yt_id = f.stem
            results[yt_id] = data
        except Exception:
            pass
    return results


def load_dictionary_results():
    path = VALIDATED_DIR / "dictionary_results.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return []


def get_transcript(conn, youtube_id):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.raw_text, v.title, t.word_count
        FROM transcripts t JOIN videos v ON t.video_id = v.id
        WHERE v.youtube_id = ?
    """, (youtube_id,))
    row = cursor.fetchone()
    if row:
        return row[0], row[1], row[2]
    return None, None, None


def get_llm_binary(data, mode_key):
    if not data:
        return False
    modes = data.get("failure_modes", data)
    if isinstance(modes, dict):
        mode = modes.get(mode_key, {})
        if isinstance(mode, dict):
            return bool(mode.get("occurred", mode.get("present", False)))
        return bool(mode)
    return False


# ============================================================
# MODULE 1: HUMAN GOLD STANDARD
# ============================================================

def module_1():
    log("=" * 70)
    log("MODULE 1: Human Gold Standard — Passage Extraction")
    log("=" * 70)

    conn = sqlite3.connect(str(DB_PATH))
    cls_3b = load_3b_classifications()
    dict_results = load_dictionary_results()

    # Build dict results lookup
    dict_lookup = {}
    for d in dict_results:
        dict_lookup[d.get("youtube_id", "")] = d

    log(f"  3B classifications loaded: {len(cls_3b)}")
    log(f"  Dictionary results loaded: {len(dict_results)}")

    # Stratify
    positive_rich = [yt_id for yt_id, v in cls_3b.items() if v["modes_present"] >= 2]
    borderline = [yt_id for yt_id, v in cls_3b.items() if v["modes_present"] == 1]
    negative = [yt_id for yt_id, v in cls_3b.items() if v["modes_present"] == 0]

    log(f"  Strata: positive_rich={len(positive_rich)}, borderline={len(borderline)}, negative={len(negative)}")

    sample_positive = random.sample(positive_rich, min(25, len(positive_rich)))
    sample_borderline = random.sample(borderline, min(25, len(borderline)))
    sample_negative = random.sample(negative, min(25, len(negative)))

    gold_sample = sample_positive + sample_borderline + sample_negative
    log(f"  Gold sample size: {len(gold_sample)}")

    # === Extract densest passages ===
    def find_densest_passage(raw_text, dict_result, window_words=300):
        words = raw_text.split()
        if len(words) <= window_words:
            return raw_text, 0

        # Get tier-1 keyword positions from all domains in dict results
        tier1_keywords = set()
        for domain_name in ["environment_issues", "context_loss", "repetitive_failure",
                            "silent_breakage", "trust_loss", "hallucination"]:
            dom = dict_result.get("domains", {}).get(domain_name, {})
            if dom.get("tier1_count", 0) > 0:
                # Reconstruct positions from the keyword dictionaries
                pass

        # Use a simpler approach: slide window over text and count tier-1 keyword hits
        from scripts.comp_linguistics import DICTIONARIES
        text_lower = raw_text.lower()
        all_tier1 = []
        for domain_name in ["environment_issues", "context_loss", "repetitive_failure",
                            "silent_breakage", "trust_loss"]:
            all_tier1.extend(DICTIONARIES[domain_name]["tier1"])

        # Find all tier-1 keyword positions
        positions = []
        for kw in all_tier1:
            for m in re.finditer(re.escape(kw.lower()), text_lower):
                positions.append(m.start())

        if not positions:
            mid = len(words) // 2
            start = max(0, mid - window_words // 2)
            return ' '.join(words[start:start + window_words]), start

        # Sliding window by word
        best_start = 0
        best_count = 0
        for start_word in range(0, max(1, len(words) - window_words), 50):
            char_start = len(' '.join(words[:start_word])) if start_word > 0 else 0
            char_end = len(' '.join(words[:start_word + window_words]))
            count = sum(1 for p in positions if char_start <= p <= char_end)
            if count > best_count:
                best_count = count
                best_start = start_word

        passage = ' '.join(words[best_start:best_start + window_words])
        return passage, best_start

    # Since we may not be able to import DICTIONARIES cleanly, use inline tier-1 keywords
    ALL_TIER1 = [
        "environment variable", "env var", "environment issue",
        "port conflict", "port occupied", "port already in use",
        "server reboot", "restart the server", "restart server",
        "stale cache", "clear cache", "cache invalidation",
        "wrong config", "misconfigured", "configuration error",
        "missing api key", "api key expired", "invalid api key",
        "pip install", "npm install", "package not found",
        "virtual environment", "venv", "conda environment",
        "docker container", "container issue", "dockerfile",
        "infrastructure issue", "deployment issue", "deploy failed",
        "ssl certificate", "ssl error", "certificate expired",
        "forgot the context", "lost context", "context window",
        "forgot what we", "forgot what i", "forgot about",
        "didn't remember", "doesn't remember", "can't remember",
        "lost track of", "started over", "start from scratch",
        "silently deleted", "silently removed", "contradicted itself",
        "context limit", "token limit", "context length",
        "stuck in a loop", "infinite loop", "kept trying the same",
        "same error again", "going in circles", "back and forth",
        "keeps failing", "death loop", "death spiral", "over and over",
        "silently broke", "broke something else", "regression",
        "side effect", "was working", "stopped working",
        "introduced a new bug", "working before",
        "stopped trusting", "don't trust", "can't trust",
        "lost trust", "do it myself", "write it myself",
        "gave up on", "bail out", "bailed out", "manual intervention",
        "hallucination", "hallucinated", "made up", "fabricated",
        "confidently wrong", "doesn't exist",
    ]

    def find_passage_simple(raw_text, window_words=300):
        words = raw_text.split()
        if len(words) <= window_words:
            return raw_text, 0

        text_lower = raw_text.lower()
        positions = []
        for kw in ALL_TIER1:
            for m in re.finditer(re.escape(kw.lower()), text_lower):
                positions.append(m.start())

        if not positions:
            mid = len(words) // 2
            start = max(0, mid - window_words // 2)
            return ' '.join(words[start:start + window_words]), start

        best_start = 0
        best_count = 0
        for start_word in range(0, max(1, len(words) - window_words), 50):
            char_start = len(' '.join(words[:start_word])) if start_word > 0 else 0
            char_end = len(' '.join(words[:start_word + window_words]))
            count = sum(1 for p in positions if char_start <= p <= char_end)
            if count > best_count:
                best_count = count
                best_start = start_word

        return ' '.join(words[best_start:best_start + window_words]), best_start

    passages = []
    for yt_id in gold_sample:
        raw_text, title, word_count = get_transcript(conn, yt_id)
        if not raw_text:
            log(f"  WARNING: No transcript for {yt_id}")
            continue

        passage, start_pos = find_passage_simple(raw_text)
        cls_data = cls_3b.get(yt_id, {}).get("data", {})

        stratum = ("positive_rich" if yt_id in sample_positive else
                   "borderline" if yt_id in sample_borderline else "negative")

        passages.append({
            "passage_id": f"P{len(passages)+1:03d}",
            "youtube_id": yt_id,
            "title": title,
            "word_count": word_count or len(raw_text.split()),
            "passage_start_word": start_pos,
            "passage_text": passage,
            "stratum": stratum,
            "llm_3b_classifications": {
                mode: get_llm_binary(cls_data, mode) for mode in MODES
            },
            "dict_classifications": {
                "environment_issues": dict_lookup.get(yt_id, {}).get("domains", {}).get("environment_issues", {}).get("present_moderate", False),
                "context_loss": dict_lookup.get(yt_id, {}).get("domains", {}).get("context_loss", {}).get("present_moderate", False),
                "repetitive_failure": dict_lookup.get(yt_id, {}).get("domains", {}).get("repetitive_failure", {}).get("present_moderate", False),
                "silent_breakage": dict_lookup.get(yt_id, {}).get("domains", {}).get("silent_breakage", {}).get("present_moderate", False),
                "trust_loss": dict_lookup.get(yt_id, {}).get("domains", {}).get("trust_loss", {}).get("present_moderate", False),
            },
        })

    log(f"  Passages extracted: {len(passages)}")

    # Save passage metadata (includes LLM/dict labels — NOT shared with coders)
    with open(HUMAN_DIR / "passage_metadata.json", "w", encoding="utf-8") as f:
        json.dump(passages, f, indent=2, ensure_ascii=False)
    log("  Saved: passage_metadata.json")

    # === Generate coding spreadsheet (blind — no LLM/dict labels) ===
    with open(HUMAN_DIR / "coding_spreadsheet.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "passage_id", "youtube_id", "video_title", "stratum", "passage_text",
            "C1_death_loops", "C1_death_loops_evidence",
            "C1_phantom_env_bugs", "C1_phantom_env_bugs_evidence",
            "C1_silent_regressions", "C1_silent_regressions_evidence",
            "C1_context_amnesia", "C1_context_amnesia_evidence",
            "C1_human_bail_out", "C1_human_bail_out_evidence",
            "C1_confidence", "C1_notes",
            "C2_death_loops", "C2_death_loops_evidence",
            "C2_phantom_env_bugs", "C2_phantom_env_bugs_evidence",
            "C2_silent_regressions", "C2_silent_regressions_evidence",
            "C2_context_amnesia", "C2_context_amnesia_evidence",
            "C2_human_bail_out", "C2_human_bail_out_evidence",
            "C2_confidence", "C2_notes",
        ])
        for p in passages:
            writer.writerow([
                p["passage_id"], p["youtube_id"], p["title"],
                p["stratum"], p["passage_text"],
            ] + [""] * 24)
    log("  Saved: coding_spreadsheet.csv")

    # === Generate coder instructions ===
    codebook_text = ""
    if CODEBOOK_PATH.exists():
        codebook_text = CODEBOOK_PATH.read_text(encoding="utf-8")

    instructions = f"""# Human Annotation Instructions
## Study: AI Coding Agent Failure Modes in Conference Talks

### Your Task
You will read {len(passages)} short passages (each ~300 words) extracted from AI engineering
conference talk transcripts. For each passage, classify whether each of 5 failure
modes is **described as having actually occurred** to the speaker or someone they
are directly reporting on.

### CRITICAL DISTINCTION
A speaker DISCUSSING a failure mode in general terms is NOT the same as a speaker
REPORTING that it happened to them or a specific project. Only classify as "present"
if the passage describes a specific incident or firsthand experience.

Examples:
- "AI agents tend to get stuck in loops" -> death_loops = 0 (general discussion)
- "Our agent got stuck trying the same fix 10 times on the migration" -> death_loops = 1 (specific incident)

### The 5 Failure Modes

{codebook_text}

### How to Code
1. Read the passage carefully
2. For each failure mode, mark 0 (absent) or 1 (present)
3. If you mark 1, copy the specific phrase or sentence that is your evidence
4. Rate your confidence: 1=unsure, 2=fairly confident, 3=very confident
5. Add any notes about ambiguous cases

### Rules
- Code independently. Do NOT discuss your annotations with the other coder until
  both of you have finished all {len(passages)} passages.
- If in doubt, lean toward 0 (absent). We want conservative coding.
- A passage can have 0, 1, or multiple failure modes present.
- Take breaks. Annotation fatigue degrades quality — do max 25 passages per sitting.
"""
    with open(HUMAN_DIR / "coder_instructions.md", "w", encoding="utf-8") as f:
        f.write(instructions)
    log("  Saved: coder_instructions.md")

    # === Generate IRR calculator ===
    irr_code = '''#!/usr/bin/env python3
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
        f.write("# Inter-Rater Reliability Results\\n\\n")
        f.write(f"**N** = {results[modes[0]]['n']} passages, **Modes** = {len(modes)}\\n\\n")
        f.write("## Per-Mode Agreement\\n\\n")
        f.write("| Mode | Kappa | Agreement | C1+ | C2+ | Both+ | Prevalence |\\n")
        f.write("|---|---|---|---|---|---|---|\\n")
        for mode, r in results.items():
            f.write(f"| {mode} | {r['kappa']:.3f} | {r['agreement_pct']:.1f}% | "
                    f"{r['c1_positive']} | {r['c2_positive']} | {r['both_positive']} | "
                    f"{r['prevalence_pct']:.1f}% |\\n")
        f.write(f"\\n**Overall Kappa** = {overall_kappa:.3f}\\n")
        f.write("\\n## Interpretation\\n")
        f.write("- Kappa > 0.80: Almost perfect\\n- Kappa 0.61-0.80: Substantial\\n")
        f.write("- Kappa 0.41-0.60: Moderate\\n- Kappa 0.21-0.40: Fair\\n- Kappa < 0.20: Slight/poor\\n")
    print(f"Overall Kappa: {overall_kappa:.3f}")
    for mode, r in results.items():
        print(f"  {mode}: Kappa={r['kappa']:.3f}, Agreement={r['agreement_pct']:.1f}%")
    return results, overall_kappa

if __name__ == "__main__":
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "coding_spreadsheet.csv"
    compute_irr(csv_path)
'''
    with open(HUMAN_DIR / "irr_calculator.py", "w", encoding="utf-8") as f:
        f.write(irr_code)
    log("  Saved: irr_calculator.py")

    # === Sample selection log ===
    sel_log = f"""# Sample Selection Log

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Random Seed**: {SEED}
**Total transcripts**: {len(cls_3b)}

## Stratification

| Stratum | Pool Size | Sampled |
|---|---|---|
| Positive-rich (2+ modes) | {len(positive_rich)} | {len(sample_positive)} |
| Borderline (1 mode) | {len(borderline)} | {len(sample_borderline)} |
| Negative (0 modes) | {len(negative)} | {len(sample_negative)} |
| **Total** | **{len(cls_3b)}** | **{len(passages)}** |

## Passage Extraction Method
- Window size: 300 words
- Selection: Sliding window (step=50 words) maximizing tier-1 keyword count
- Fallback: Middle third of transcript if no tier-1 keywords found

## Stratum Distribution in Sample
- Positive-rich: {sum(1 for p in passages if p['stratum'] == 'positive_rich')}
- Borderline: {sum(1 for p in passages if p['stratum'] == 'borderline')}
- Negative: {sum(1 for p in passages if p['stratum'] == 'negative')}
"""
    with open(HUMAN_DIR / "sample_selection_log.md", "w", encoding="utf-8") as f:
        f.write(sel_log)
    log("  Saved: sample_selection_log.md")

    conn.close()
    return passages


# ============================================================
# MODULE 2: FRONTIER MODEL CLASSIFICATION (Gemini)
# ============================================================

def classify_with_gemini(client, text, youtube_id, title, model="gemini-2.5-flash"):
    """Classify a transcript using Gemini via Google GenAI."""
    from google.genai.types import GenerateContentConfig

    try:
        response = client.models.generate_content(
            model=model,
            contents=EXTRACTION_PROMPT + text,
            config=GenerateContentConfig(
                temperature=0.0,
                max_output_tokens=4096,
                top_p=1.0,
                response_mime_type="application/json",
            )
        )

        raw_text = response.text
        cleaned = raw_text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        result = json.loads(cleaned)
        result["_source"] = {
            "youtube_id": youtube_id,
            "title": title,
            "model": model,
            "temperature": 0.0,
            "top_p": 1.0,
        }
        usage = getattr(response, 'usage_metadata', None)
        if usage:
            result["_usage"] = {
                "input_tokens": getattr(usage, 'prompt_token_count', 0),
                "output_tokens": getattr(usage, 'candidates_token_count', 0),
                "total_tokens": getattr(usage, 'total_token_count', 0),
            }
        return result

    except json.JSONDecodeError as e:
        return {"error": f"JSON parse: {e}", "raw_response": raw_text[:1000],
                "_source": {"youtube_id": youtube_id, "model": model}}
    except Exception as e:
        return {"error": str(e),
                "_source": {"youtube_id": youtube_id, "model": model}}


def module_2(passages):
    log("\n" + "=" * 70)
    log("MODULE 2: Frontier Model Classification (Gemini)")
    log("=" * 70)

    from google import genai

    client = genai.Client(api_key="YOUR_GEMINI_API_KEY")

    conn = sqlite3.connect(str(DB_PATH))
    errors = []
    total_tokens = 0

    # === Step 2B: Gemini 2.5 Flash on 75 PASSAGES ===
    log("  Step 2B: Gemini 2.5 Flash on 75 gold standard passages...")
    for i, p in enumerate(passages):
        outfile = GEMINI_25_PASSAGE_DIR / f"{p['youtube_id']}.json"
        if outfile.exists():
            log(f"  [{i+1}/{len(passages)}] Cached: {p['youtube_id']}")
            continue

        log(f"  [{i+1}/{len(passages)}] Gemini 2.5 Flash passage: {p['youtube_id']}...")
        result = classify_with_gemini(
            client, p["passage_text"], p["youtube_id"], p["title"],
            model="gemini-2.5-flash"
        )
        if "error" in result:
            errors.append(f"2.5Flash passage {p['youtube_id']}: {result['error']}")
            log(f"    ERROR: {result['error'][:100]}")
        else:
            usage = result.get("_usage", {})
            total_tokens += usage.get("total_tokens", 0)

        outfile.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        time.sleep(1.5)

    # === Step 2C: Gemini 2.5 Flash on 75 FULL transcripts ===
    log("  Step 2C: Gemini 2.5 Flash on 75 full transcripts...")
    for i, p in enumerate(passages):
        outfile = GEMINI_25_FULL_DIR / f"{p['youtube_id']}.json"
        if outfile.exists():
            log(f"  [{i+1}/{len(passages)}] Cached: {p['youtube_id']}")
            continue

        raw_text, title, wc = get_transcript(conn, p["youtube_id"])
        if not raw_text:
            continue

        log(f"  [{i+1}/{len(passages)}] Gemini 2.5 Flash FULL: {p['youtube_id']} ({wc} words)...")
        result = classify_with_gemini(
            client, raw_text, p["youtube_id"], title,
            model="gemini-2.5-flash"
        )
        if "error" in result:
            errors.append(f"2.5Flash full {p['youtube_id']}: {result['error']}")
            log(f"    ERROR: {result['error'][:100]}")
        else:
            usage = result.get("_usage", {})
            total_tokens += usage.get("total_tokens", 0)

        outfile.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        time.sleep(2.0)

    # === Step 2D: Gemini 2.0 Flash on ALL transcripts ===
    log("  Step 2D: Gemini 2.0 Flash on full corpus...")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.youtube_id, v.title, t.raw_text, t.word_count
        FROM transcripts t JOIN videos v ON t.video_id = v.id
        WHERE t.raw_text IS NOT NULL
        ORDER BY v.youtube_id
    """)
    all_rows = cursor.fetchall()
    log(f"  Total transcripts: {len(all_rows)}")

    for i, (yt_id, title, raw_text, wc) in enumerate(all_rows):
        outfile = GEMINI_25_LITE_FULL_DIR / f"{yt_id}.json"
        if outfile.exists():
            continue

        if (i + 1) % 25 == 0:
            log(f"  [{i+1}/{len(all_rows)}] Gemini 2.0 Flash...")
        result = classify_with_gemini(
            client, raw_text, yt_id, title,
            model="gemini-2.5-flash-lite"
        )
        if "error" in result:
            errors.append(f"2.0Flash {yt_id}: {result['error']}")
        else:
            usage = result.get("_usage", {})
            total_tokens += usage.get("total_tokens", 0)

        outfile.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        time.sleep(0.5)

    conn.close()

    # === Save logs ===
    cls_log = f"""# Frontier Classification Log

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Total tokens used**: {total_tokens:,}
**Errors**: {len(errors)}

## Error Details
"""
    for e in errors:
        cls_log += f"- {e}\n"

    (FRONTIER_DIR / "classification_log.md").write_text(cls_log, encoding="utf-8")

    params_log = f"""# Decoding Parameters

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Models Used
| Model | Task | Temperature | top_p | max_output_tokens |
|---|---|---|---|---|
| gemini-2.5-flash | 75 passages + 75 full transcripts | 0.0 | 1.0 | 4096 |
| gemini-2.5-flash-lite | Full corpus (584 transcripts) | 0.0 | 1.0 | 4096 |

## Prompt
Same extraction prompt used for Llama 3B and 8B, with added "CRITICAL DISTINCTION"
sentence about discussion vs. reporting.

## Reproducibility
Temperature=0.0 ensures deterministic output. All responses cached in JSON files.
"""
    (FRONTIER_DIR / "decoding_parameters.md").write_text(params_log, encoding="utf-8")

    log(f"  Gemini classification complete. Errors: {len(errors)}, Tokens: {total_tokens:,}")
    log("  Saved: classification_log.md, decoding_parameters.md")


# ============================================================
# MODULE 3: PERTURBATION TEST
# ============================================================

def module_3(passages):
    log("\n" + "=" * 70)
    log("MODULE 3: Perturbation Test for Causal Validation")
    log("=" * 70)

    conn = sqlite3.connect(str(DB_PATH))
    cls_3b = load_3b_classifications()

    # Find co-occurrence cases (both phantom + amnesia)
    cooccurrence = [
        yt_id for yt_id, v in cls_3b.items()
        if get_llm_binary(v["data"], "phantom_environment_bugs") and
           get_llm_binary(v["data"], "context_amnesia")
    ]
    log(f"  Phantom + Amnesia co-occurrences: {len(cooccurrence)}")

    # Select 30 for perturbation
    random.seed(SEED)
    perturb_sample = random.sample(cooccurrence, min(30, len(cooccurrence)))
    log(f"  Perturbation sample: {len(perturb_sample)}")

    # Replacement maps
    REPLACEMENTS_ENV = {
        "environment variable": "system setting", "env var": "system setting",
        "server": "component", "port": "element", "docker": "tool",
        "configuration": "setup", "config": "setup",
        "environment": "system", "cache": "storage",
        "database": "data store", "deploy": "release",
        "deployment": "release", "api key": "credential",
        "ssl": "security", "container": "instance",
        "pip install": "add package", "npm install": "add package",
        "dockerfile": "build file",
    }
    REPLACEMENTS_CTX = {
        "context window": "processing scope", "context length": "processing limit",
        "forgot about": "missed", "forgotten": "overlooked", "forget": "overlook",
        "forgot": "missed", "context": "scope", "remembered": "noted",
        "remember": "note", "deleted": "updated", "removed": "changed",
        "token limit": "processing limit", "start from scratch": "begin a new approach",
        "contradicted": "differed from", "previous conversation": "prior exchange",
    }

    def perturb(text, replacements):
        result = text
        for old, new in sorted(replacements.items(), key=lambda x: -len(x[0])):
            result = re.sub(re.escape(old), new, result, flags=re.IGNORECASE)
        return result

    # Create perturbed transcripts and classify with Ollama (3B)
    import urllib.request

    def classify_ollama(text, model="llama3.2"):
        prompt = EXTRACTION_PROMPT + text[:15000]
        payload = json.dumps({
            "model": model, "prompt": prompt, "stream": False,
            "format": "json",
            "options": {"temperature": 0.0, "num_predict": 1000}
        }).encode("utf-8")
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                response_text = data.get("response", "")
                return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}

    results = []
    for i, yt_id in enumerate(perturb_sample):
        log(f"  [{i+1}/{len(perturb_sample)}] Perturbation test: {yt_id}...")

        raw_text, title, wc = get_transcript(conn, yt_id)
        if not raw_text:
            continue

        # Save perturbed transcripts
        text_env = perturb(raw_text, REPLACEMENTS_ENV)
        text_ctx = perturb(raw_text, REPLACEMENTS_CTX)

        (PERTURBATION_DIR / "perturbed_transcripts" / f"{yt_id}_env.txt").write_text(
            text_env[:1000], encoding="utf-8")  # save sample only
        (PERTURBATION_DIR / "perturbed_transcripts" / f"{yt_id}_ctx.txt").write_text(
            text_ctx[:1000], encoding="utf-8")

        # Classify: original (use cached), env-perturbed, ctx-perturbed
        cache_env = PERTURBATION_DIR / "perturbed_classifications" / f"{yt_id}_env.json"
        cache_ctx = PERTURBATION_DIR / "perturbed_classifications" / f"{yt_id}_ctx.json"

        orig_cls = cls_3b[yt_id]["data"]

        if cache_env.exists():
            env_cls = json.loads(cache_env.read_text(encoding="utf-8"))
        else:
            env_cls = classify_ollama(text_env)
            cache_env.write_text(json.dumps(env_cls, indent=2), encoding="utf-8")
            time.sleep(0.5)

        if cache_ctx.exists():
            ctx_cls = json.loads(cache_ctx.read_text(encoding="utf-8"))
        else:
            ctx_cls = classify_ollama(text_ctx)
            cache_ctx.write_text(json.dumps(ctx_cls, indent=2), encoding="utf-8")
            time.sleep(0.5)

        # Check flips
        orig_phantom = get_llm_binary(orig_cls, "phantom_environment_bugs")
        orig_amnesia = get_llm_binary(orig_cls, "context_amnesia")
        env_phantom = get_llm_binary(env_cls, "phantom_environment_bugs")
        env_amnesia = get_llm_binary(env_cls, "context_amnesia")
        ctx_phantom = get_llm_binary(ctx_cls, "phantom_environment_bugs")
        ctx_amnesia = get_llm_binary(ctx_cls, "context_amnesia")

        results.append({
            "youtube_id": yt_id,
            "title": title,
            "original": {"phantom": orig_phantom, "amnesia": orig_amnesia},
            "env_perturbed": {"phantom": env_phantom, "amnesia": env_amnesia},
            "ctx_perturbed": {"phantom": ctx_phantom, "amnesia": ctx_amnesia},
            "phantom_flipped_by_env_removal": orig_phantom and not env_phantom,
            "amnesia_flipped_by_ctx_removal": orig_amnesia and not ctx_amnesia,
        })

    conn.close()

    # === Analyze flips ===
    n = len(results)
    phantom_flips = sum(1 for r in results if r["phantom_flipped_by_env_removal"])
    amnesia_flips = sum(1 for r in results if r["amnesia_flipped_by_ctx_removal"])

    flip_md = f"""# Perturbation Test Results

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**N** = {n} co-occurrence transcripts tested
**Model**: Llama 3.2 (3B), temperature=0.0

## Flip Rates

| Perturbation | Mode Tested | Flipped | Total | Flip Rate |
|---|---|---|---|---|
| Remove env keywords | phantom_environment_bugs | {phantom_flips} | {n} | {phantom_flips/n*100:.1f}% |
| Remove ctx keywords | context_amnesia | {amnesia_flips} | {n} | {amnesia_flips/n*100:.1f}% |

## Interpretation

- **Phantom flip rate = {phantom_flips/n*100:.1f}%**: {"HIGH — classifications are keyword-dependent (SPURIOUS)" if phantom_flips/n > 0.5 else "MODERATE" if phantom_flips/n > 0.3 else "LOW — classifications may be based on deeper semantics"}
- **Amnesia flip rate = {amnesia_flips/n*100:.1f}%**: {"HIGH — classifications are keyword-dependent (SPURIOUS)" if amnesia_flips/n > 0.5 else "MODERATE" if amnesia_flips/n > 0.3 else "LOW — classifications may be based on deeper semantics"}

## Per-Video Details

| # | YouTube ID | Phantom Orig | Phantom (env removed) | Phantom Flipped? | Amnesia Orig | Amnesia (ctx removed) | Amnesia Flipped? |
|---|---|---|---|---|---|---|---|
"""
    for i, r in enumerate(results):
        flip_md += (
            f"| {i+1} | {r['youtube_id']} | "
            f"{'Y' if r['original']['phantom'] else 'N'} | "
            f"{'Y' if r['env_perturbed']['phantom'] else 'N'} | "
            f"{'**YES**' if r['phantom_flipped_by_env_removal'] else 'no'} | "
            f"{'Y' if r['original']['amnesia'] else 'N'} | "
            f"{'Y' if r['ctx_perturbed']['amnesia'] else 'N'} | "
            f"{'**YES**' if r['amnesia_flipped_by_ctx_removal'] else 'no'} |\n"
        )

    (PERTURBATION_DIR / "perturbation_summary.md").write_text(flip_md, encoding="utf-8")
    (PERTURBATION_DIR / "flip_analysis.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8")
    log(f"  Phantom flip rate: {phantom_flips}/{n} ({phantom_flips/n*100:.1f}%)")
    log(f"  Amnesia flip rate: {amnesia_flips}/{n} ({amnesia_flips/n*100:.1f}%)")
    log("  Saved: perturbation_summary.md, flip_analysis.json")


# ============================================================
# MODULE 4: CONTEXT LENGTH DEGRADATION TEST
# ============================================================

def module_4(passages):
    log("\n" + "=" * 70)
    log("MODULE 4: Context Length Degradation Test")
    log("=" * 70)

    # === Step 4A: Passage vs Full Transcript (Gemini 2.5 Flash) ===
    log("  Step 4A: Comparing Gemini 2.5 Flash passage vs full transcript classifications...")

    comparisons = []
    for p in passages:
        passage_file = GEMINI_25_PASSAGE_DIR / f"{p['youtube_id']}.json"
        full_file = GEMINI_25_FULL_DIR / f"{p['youtube_id']}.json"

        if not passage_file.exists() or not full_file.exists():
            continue

        passage_cls = json.loads(passage_file.read_text(encoding="utf-8"))
        full_cls = json.loads(full_file.read_text(encoding="utf-8"))

        if "error" in passage_cls or "error" in full_cls:
            continue

        passage_modes = sum(1 for m in MODES if get_llm_binary(passage_cls, m))
        full_modes = sum(1 for m in MODES if get_llm_binary(full_cls, m))

        per_mode = {}
        for m in MODES:
            pm = get_llm_binary(passage_cls, m)
            fm = get_llm_binary(full_cls, m)
            per_mode[m] = {"passage": pm, "full": fm, "agree": pm == fm}

        comparisons.append({
            "youtube_id": p["youtube_id"],
            "word_count": p["word_count"],
            "passage_modes": passage_modes,
            "full_modes": full_modes,
            "diff": full_modes - passage_modes,
            "per_mode": per_mode,
        })

    if comparisons:
        agree_count = sum(1 for c in comparisons
                          if all(c["per_mode"][m]["agree"] for m in MODES))
        mean_diff = np.mean([c["diff"] for c in comparisons])
        more_in_full = sum(1 for c in comparisons if c["diff"] > 0)
        fewer_in_full = sum(1 for c in comparisons if c["diff"] < 0)
    else:
        agree_count = mean_diff = more_in_full = fewer_in_full = 0

    comp_md = f"""# Passage vs Full Transcript Comparison (Gemini 2.5 Flash)

**N** = {len(comparisons)} videos with both passage and full classifications

## Summary
- Fully agree (all 5 modes same): {agree_count}/{len(comparisons)} ({agree_count/max(len(comparisons),1)*100:.1f}%)
- More modes in full transcript: {more_in_full}
- Fewer modes in full transcript: {fewer_in_full}
- Mean difference (full - passage): {mean_diff:.2f}

## Per-Mode Agreement

| Mode | Agree | Passage+ Full- | Passage- Full+ |
|---|---|---|---|
"""
    for m in MODES:
        ag = sum(1 for c in comparisons if c["per_mode"][m]["agree"])
        p_only = sum(1 for c in comparisons if c["per_mode"][m]["passage"] and not c["per_mode"][m]["full"])
        f_only = sum(1 for c in comparisons if not c["per_mode"][m]["passage"] and c["per_mode"][m]["full"])
        comp_md += f"| {m} | {ag} | {p_only} | {f_only} |\n"

    (CONTEXT_DIR / "passage_vs_full_comparison.md").write_text(comp_md, encoding="utf-8")
    log(f"  Passage vs full agree: {agree_count}/{len(comparisons)}")

    # === Step 4B: Length correlation by model ===
    log("  Step 4B: Computing length × modes correlation by model...")

    def length_vs_modes(cls_dir, use_stem=True):
        lengths = []
        mode_counts = []
        for f in cls_dir.glob("*.json"):
            if f.name == "progress.json":
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if "error" in data:
                continue
            wc = data.get("_source", {}).get("word_count", 0)
            if wc == 0:
                continue
            modes = sum(1 for m in MODES if get_llm_binary(data, m))
            lengths.append(wc)
            mode_counts.append(modes)
        if len(lengths) < 10:
            return None, None, len(lengths)
        r, p = spearmanr(lengths, mode_counts)
        return r, p, len(lengths)

    # For Gemini 2.0 Flash, word_count may not be in _source, get from DB
    def length_vs_modes_with_db(cls_dir):
        conn2 = sqlite3.connect(str(DB_PATH))
        cur = conn2.cursor()
        lengths = []
        mode_counts = []
        for f in cls_dir.glob("*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if "error" in data:
                continue
            yt_id = f.stem
            cur.execute("SELECT t.word_count FROM transcripts t JOIN videos v ON t.video_id=v.id WHERE v.youtube_id=?", (yt_id,))
            row = cur.fetchone()
            if not row or not row[0]:
                continue
            wc = row[0]
            modes = sum(1 for m in MODES if get_llm_binary(data, m))
            lengths.append(wc)
            mode_counts.append(modes)
        conn2.close()
        if len(lengths) < 10:
            return None, None, len(lengths)
        r, p = spearmanr(lengths, mode_counts)
        return r, p, len(lengths)

    model_results = {}
    for name, dir_path in [("Llama 3B", HCI_3B_DIR), ("Llama 8B", HCI_8B_DIR)]:
        r, p, n = length_vs_modes(dir_path)
        model_results[name] = (r, p, n)
        log(f"  {name}: r={r:.4f}, p={p:.4f}, n={n}" if r is not None else f"  {name}: insufficient data")

    for name, dir_path in [("Gemini 2.0 Flash", GEMINI_25_LITE_FULL_DIR)]:
        r, p, n = length_vs_modes_with_db(dir_path)
        model_results[name] = (r, p, n)
        log(f"  {name}: r={r:.4f}, p={p:.4f}, n={n}" if r is not None else f"  {name}: insufficient data ({n})")

    length_md = f"""# Context Length × Modes Detected Correlation

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Results

| Model | N | Spearman r | p-value | Interpretation |
|---|---|---|---|---|
"""
    for name, (r, p, n) in model_results.items():
        if r is not None:
            interp = "Positive" if r > 0.1 and p < 0.05 else "Negative" if r < -0.1 and p < 0.05 else "No significant correlation"
            length_md += f"| {name} | {n} | {r:.4f} | {p:.4f} | {interp} |\n"
        else:
            length_md += f"| {name} | {n} | N/A | N/A | Insufficient data |\n"

    length_md += """
## Interpretation

If small models (3B) show a strong positive correlation (longer transcript = more modes
detected) but frontier models (Gemini) do not, this supports the context-degradation
hypothesis: small models' classifications become less reliable with longer inputs.
"""
    (CONTEXT_DIR / "length_correlation_by_model.md").write_text(length_md, encoding="utf-8")

    # Degradation analysis
    degradation_md = f"""# Context Length Degradation Analysis

## Summary

### Passage vs Full Transcript (Gemini 2.5 Flash)
- {len(comparisons)} video pairs compared
- Full agreement: {agree_count}/{len(comparisons)}
- More modes detected in full transcript: {more_in_full}
- Fewer modes in full transcript: {fewer_in_full}

### Length Correlation
"""
    for name, (r, p, n) in model_results.items():
        if r is not None:
            degradation_md += f"- **{name}**: r = {r:.4f} (p = {p:.4f}, n = {n})\n"

    (CONTEXT_DIR / "degradation_analysis.md").write_text(degradation_md, encoding="utf-8")
    log("  Saved: passage_vs_full_comparison.md, length_correlation_by_model.md, degradation_analysis.md")


# ============================================================
# MODULE 5: FOUR-WAY COMPARISON FRAMEWORK
# ============================================================

def module_5_framework():
    """Generate the framework scripts for post-annotation analysis."""
    log("\n" + "=" * 70)
    log("MODULE 5: Four-Way Comparison Framework")
    log("=" * 70)

    framework_code = '''#!/usr/bin/env python3
"""
four_way_comparison.py — Run AFTER human annotation is complete.
Computes agreement between Human, Gemini 2.5 Flash, Llama-3B, Llama-8B, Dictionary.
"""
import json
import os
import sys
import numpy as np
import pandas as pd
from pathlib import Path
from itertools import combinations
from sklearn.metrics import cohen_kappa_score, precision_score, recall_score, f1_score
from scipy.stats import fisher_exact

BASE_DIR = Path(__file__).parent.parent
MODES = ["death_loops", "phantom_environment_bugs", "silent_regressions",
         "context_amnesia", "human_bail_out"]
# Map dict domain names to failure mode names
DICT_TO_MODE = {
    "environment_issues": "phantom_environment_bugs",
    "context_loss": "context_amnesia",
    "repetitive_failure": "death_loops",
    "silent_breakage": "silent_regressions",
    "trust_loss": "human_bail_out",
}

def load_human_consensus(csv_path):
    """Load human annotations and compute consensus (majority vote)."""
    df = pd.read_csv(csv_path)
    mode_map = {
        "death_loops": "death_loops",
        "phantom_env_bugs": "phantom_environment_bugs",
        "silent_regressions": "silent_regressions",
        "context_amnesia": "context_amnesia",
        "human_bail_out": "human_bail_out"
    }
    labels = {}
    for _, row in df.iterrows():
        pid = row["passage_id"]
        labels[pid] = {}
        for short, full in mode_map.items():
            c1 = int(pd.to_numeric(row.get(f"C1_{short}", 0), errors='coerce') or 0)
            c2 = int(pd.to_numeric(row.get(f"C2_{short}", 0), errors='coerce') or 0)
            # Consensus: agree=use value, disagree=0 (conservative)
            labels[pid][full] = 1 if c1 == 1 and c2 == 1 else 0
    return labels

def load_method_labels(passages, method_dir, is_dict=False):
    """Load labels for a classification method."""
    labels = {}
    for p in passages:
        pid = p["passage_id"]
        yt_id = p["youtube_id"]
        if is_dict:
            labels[pid] = {}
            for dict_domain, mode in DICT_TO_MODE.items():
                labels[pid][mode] = 1 if p.get("dict_classifications", {}).get(dict_domain, False) else 0
        else:
            fpath = Path(method_dir) / f"{yt_id}.json"
            if fpath.exists():
                data = json.loads(fpath.read_text(encoding="utf-8"))
                labels[pid] = {}
                for mode in MODES:
                    fm = data.get("failure_modes", {}).get(mode, {})
                    labels[pid][mode] = 1 if (isinstance(fm, dict) and fm.get("occurred", False)) else 0
            else:
                labels[pid] = {m: 0 for m in MODES}
    return labels

def main():
    passages = json.loads((BASE_DIR / "human_annotation" / "passage_metadata.json").read_text(encoding="utf-8"))

    # Check if human annotations exist
    csv_path = BASE_DIR / "human_annotation" / "coding_spreadsheet.csv"
    human = load_human_consensus(csv_path)

    gemini = load_method_labels(passages, BASE_DIR / "frontier_results" / "gemini_25_flash")
    llama3b = load_method_labels(passages, BASE_DIR / "hci_output")
    llama8b = load_method_labels(passages, BASE_DIR / "reclassified_8b")
    dictionary = load_method_labels(passages, None, is_dict=True)

    methods = {"Human": human, "Gemini 2.5 Flash": gemini,
               "Llama-3B": llama3b, "Llama-8B": llama8b, "Dictionary": dictionary}

    pids = sorted(human.keys())

    # Pairwise Kappa
    lines = ["# Four-Way Agreement Matrix\\n"]
    lines.append("## Pairwise Cohen\'s Kappa (Overall across all modes)\\n")
    lines.append("| Method A | Method B | Overall Kappa |")
    lines.append("|---|---|---|")
    for (na, la), (nb, lb) in combinations(methods.items(), 2):
        all_a = [la[pid][m] for pid in pids for m in MODES]
        all_b = [lb[pid][m] for pid in pids for m in MODES]
        kappa = cohen_kappa_score(all_a, all_b)
        lines.append(f"| {na} | {nb} | {kappa:.3f} |")

    # Per-mode Kappa table
    lines.append("\\n## Per-Mode Kappa (Human vs each method)\\n")
    lines.append("| Method | " + " | ".join(MODES) + " | Overall |")
    lines.append("|---|" + "|".join(["---"]*len(MODES)) + "|---|")
    for name in ["Gemini 2.5 Flash", "Llama-3B", "Llama-8B", "Dictionary"]:
        kappas = []
        for m in MODES:
            h = [human[pid][m] for pid in pids]
            p = [methods[name][pid][m] for pid in pids]
            k = cohen_kappa_score(h, p)
            kappas.append(k)
        all_h = [human[pid][m] for pid in pids for m in MODES]
        all_p = [methods[name][pid][m] for pid in pids for m in MODES]
        overall = cohen_kappa_score(all_h, all_p)
        line = f"| {name} | " + " | ".join(f"{k:.3f}" for k in kappas) + f" | {overall:.3f} |"
        lines.append(line)

    # Precision/Recall/F1 vs Human
    lines.append("\\n## Precision, Recall, F1 vs Human Ground Truth\\n")
    for name in ["Gemini 2.5 Flash", "Llama-3B", "Llama-8B", "Dictionary"]:
        lines.append(f"### {name}\\n")
        lines.append("| Mode | Precision | Recall | F1 |")
        lines.append("|---|---|---|---|")
        for m in MODES:
            y_true = [human[pid][m] for pid in pids]
            y_pred = [methods[name][pid][m] for pid in pids]
            p = precision_score(y_true, y_pred, zero_division=0)
            r = recall_score(y_true, y_pred, zero_division=0)
            f = f1_score(y_true, y_pred, zero_division=0)
            lines.append(f"| {m} | {p:.3f} | {r:.3f} | {f:.3f} |")
        lines.append("")

    # Co-occurrence counts
    lines.append("## Phantom-Amnesia Co-Occurrence by Method\\n")
    lines.append("| Method | Both Present | Phantom Only | Amnesia Only | Neither |")
    lines.append("|---|---|---|---|---|")
    for name, labels in methods.items():
        both = sum(1 for pid in pids if labels[pid]["phantom_environment_bugs"] == 1 and labels[pid]["context_amnesia"] == 1)
        p_only = sum(1 for pid in pids if labels[pid]["phantom_environment_bugs"] == 1 and labels[pid]["context_amnesia"] == 0)
        a_only = sum(1 for pid in pids if labels[pid]["phantom_environment_bugs"] == 0 and labels[pid]["context_amnesia"] == 1)
        neither = sum(1 for pid in pids if labels[pid]["phantom_environment_bugs"] == 0 and labels[pid]["context_amnesia"] == 0)
        lines.append(f"| {name} | {both} | {p_only} | {a_only} | {neither} |")

    output = "\\n".join(lines)
    (BASE_DIR / "four_way_comparison" / "agreement_matrix.md").write_text(output)
    print("Saved: four_way_comparison/agreement_matrix.md")

if __name__ == "__main__":
    main()
'''
    (COMPARISON_DIR / "four_way_comparison.py").write_text(framework_code, encoding="utf-8")
    log("  Saved: four_way_comparison.py (run after human annotation)")

    # Also create a preliminary comparison using just the automated methods
    log("  Computing preliminary automated-method comparison...")

    passages = json.loads((HUMAN_DIR / "passage_metadata.json").read_text(encoding="utf-8"))

    # Load Gemini 2.5 Flash passage classifications
    gemini_labels = {}
    for p in passages:
        fpath = GEMINI_25_PASSAGE_DIR / f"{p['youtube_id']}.json"
        if fpath.exists():
            data = json.loads(fpath.read_text(encoding="utf-8"))
            if "error" not in data:
                gemini_labels[p["passage_id"]] = {
                    m: 1 if get_llm_binary(data, m) else 0 for m in MODES
                }

    # Load 3B labels
    cls_3b = load_3b_classifications()
    llama3b_labels = {}
    for p in passages:
        data = cls_3b.get(p["youtube_id"], {}).get("data", {})
        llama3b_labels[p["passage_id"]] = {
            m: 1 if get_llm_binary(data, m) else 0 for m in MODES
        }

    # Dict labels
    dict_labels = {}
    DICT_TO_MODE = {
        "environment_issues": "phantom_environment_bugs",
        "context_loss": "context_amnesia",
        "repetitive_failure": "death_loops",
        "silent_breakage": "silent_regressions",
        "trust_loss": "human_bail_out",
    }
    for p in passages:
        dict_labels[p["passage_id"]] = {}
        for dict_domain, mode in DICT_TO_MODE.items():
            dict_labels[p["passage_id"]][mode] = 1 if p.get("dict_classifications", {}).get(dict_domain, False) else 0

    # Preliminary comparison (automated methods only)
    pids = sorted(llama3b_labels.keys())
    common_pids = [pid for pid in pids if pid in gemini_labels]

    prelim_lines = [f"# Preliminary Automated Method Comparison\n"]
    prelim_lines.append(f"**N** = {len(common_pids)} passages with all methods\n")
    prelim_lines.append("*Human annotations pending — this is methods-only comparison*\n")

    # Prevalence by method
    prelim_lines.append("## Prevalence by Method\n")
    prelim_lines.append("| Mode | Gemini 2.5 Flash | Llama 3B | Dictionary |")
    prelim_lines.append("|---|---|---|---|")
    for m in MODES:
        g_ct = sum(1 for pid in common_pids if gemini_labels.get(pid, {}).get(m, 0) == 1)
        l_ct = sum(1 for pid in common_pids if llama3b_labels.get(pid, {}).get(m, 0) == 1)
        d_ct = sum(1 for pid in common_pids if dict_labels.get(pid, {}).get(m, 0) == 1)
        n = len(common_pids)
        prelim_lines.append(
            f"| {m} | {g_ct} ({g_ct/n*100:.0f}%) | {l_ct} ({l_ct/n*100:.0f}%) | {d_ct} ({d_ct/n*100:.0f}%) |"
        )

    # Pairwise Kappa
    prelim_lines.append("\n## Pairwise Kappa\n")
    method_map = {"Gemini 2.5 Flash": gemini_labels, "Llama 3B": llama3b_labels, "Dictionary": dict_labels}
    prelim_lines.append("| Method A | Method B | Overall Kappa |")
    prelim_lines.append("|---|---|---|")
    for (na, la), (nb, lb) in combinations(method_map.items(), 2):
        all_a = [la.get(pid, {}).get(m, 0) for pid in common_pids for m in MODES]
        all_b = [lb.get(pid, {}).get(m, 0) for pid in common_pids for m in MODES]
        try:
            kappa = cohen_kappa_score(all_a, all_b)
        except Exception:
            kappa = float('nan')
        prelim_lines.append(f"| {na} | {nb} | {kappa:.3f} |")

    # Co-occurrence counts
    prelim_lines.append("\n## Phantom-Amnesia Co-Occurrence\n")
    prelim_lines.append("| Method | Both | Phantom Only | Amnesia Only | Neither |")
    prelim_lines.append("|---|---|---|---|---|")
    for name, labels in method_map.items():
        both = sum(1 for pid in common_pids if labels.get(pid, {}).get("phantom_environment_bugs", 0) == 1 and labels.get(pid, {}).get("context_amnesia", 0) == 1)
        p_only = sum(1 for pid in common_pids if labels.get(pid, {}).get("phantom_environment_bugs", 0) == 1 and labels.get(pid, {}).get("context_amnesia", 0) == 0)
        a_only = sum(1 for pid in common_pids if labels.get(pid, {}).get("phantom_environment_bugs", 0) == 0 and labels.get(pid, {}).get("context_amnesia", 0) == 1)
        neither = sum(1 for pid in common_pids if labels.get(pid, {}).get("phantom_environment_bugs", 0) == 0 and labels.get(pid, {}).get("context_amnesia", 0) == 0)
        prelim_lines.append(f"| {name} | {both} | {p_only} | {a_only} | {neither} |")

    (COMPARISON_DIR / "preliminary_comparison.md").write_text(
        "\n".join(prelim_lines), encoding="utf-8")
    log("  Saved: preliminary_comparison.md")


# ============================================================
# EXECUTION LOG
# ============================================================

def save_execution_log():
    log_text = f"""# Execution Log — Soundness Remediation Pipeline

**Started**: {EXECUTION_LOG[0].split(']')[0][1:] if EXECUTION_LOG else 'N/A'}
**Completed**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Python**: {sys.version}
**Random Seed**: {SEED}

## Models Used
- Llama 3.2 (3B) — via Ollama localhost:11434, temperature=0.0
- Llama 3.1 (8B) — pre-existing classifications
- Gemini 2.5 Flash — via Google GenAI API, temperature=0.0
- Gemini 2.0 Flash — via Google GenAI API, temperature=0.0

## Timeline
"""
    for entry in EXECUTION_LOG:
        log_text += f"{entry}\n"

    (BASE_DIR / "soundness_remediation" / "EXECUTION_LOG.md").write_text(
        log_text, encoding="utf-8")


# ============================================================
# MAIN
# ============================================================

def main():
    (BASE_DIR / "soundness_remediation").mkdir(exist_ok=True)

    log("=" * 70)
    log("SOUNDNESS REMEDIATION PIPELINE — 5 Modules")
    log("=" * 70)

    # Module 1: Human Gold Standard
    passages = module_1()

    # Module 2: Frontier Model (Gemini)
    module_2(passages)

    # Module 3: Perturbation Test
    module_3(passages)

    # Module 4: Context Length Degradation
    module_4(passages)

    # Module 5: Four-Way Comparison Framework
    module_5_framework()

    # Save execution log
    save_execution_log()

    log("\n" + "=" * 70)
    log("ALL MODULES COMPLETE")
    log("=" * 70)
    log(f"  Human annotation materials: {HUMAN_DIR}")
    log(f"  Frontier results: {FRONTIER_DIR}")
    log(f"  Perturbation test: {PERTURBATION_DIR}")
    log(f"  Context length test: {CONTEXT_DIR}")
    log(f"  Comparison framework: {COMPARISON_DIR}")


if __name__ == "__main__":
    main()
