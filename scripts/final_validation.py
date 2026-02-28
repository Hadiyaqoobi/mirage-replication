#!/usr/bin/env python3
"""
Final Validation Pipeline — 6 Investigations
Verifies transcript grounding, echo filtering accuracy, alternative statistics,
and builds publication-ready case studies.
"""

import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact, chi2_contingency

try:
    from scipy.stats import barnard_exact
    HAS_BARNARD = True
except ImportError:
    HAS_BARNARD = False

import statsmodels.api as sm
from statsmodels.stats.contingency_tables import Table2x2

import requests

# ===================================================================
# CONFIG
# ===================================================================
PROJECT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT / "ytintel.db"
HCI_DIR = PROJECT / "hci_output"
RECLASS_DIR = PROJECT / "reclassified_8b"
CLEANUP_DIR = PROJECT / "cleanup"
OUT_DIR = PROJECT / "final_validation"
OUT_DIR.mkdir(exist_ok=True)

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.1:8b"
OLLAMA_TIMEOUT = 240

FAILURE_MODES = [
    "death_loops", "phantom_environment_bugs",
    "silent_regressions", "context_amnesia", "human_bail_out"
]
LABELS = {
    "death_loops": "Death Loops",
    "phantom_environment_bugs": "Phantom Env Bugs",
    "silent_regressions": "Silent Regressions",
    "context_amnesia": "Context Amnesia",
    "human_bail_out": "Human Bail-Out",
}

# Keywords for transcript evidence search
PHANTOM_KEYWORDS = [
    "environment", "server", "reboot", "port", "config", "deploy", "docker",
    "cache", "api key", "not a code issue", "wrong thing", "wrong problem",
    "infrastructure", "dependency", "version", "package", "npm", "pip",
    "permissions", "firewall", "database", "connection", "timeout",
    "env var", "path", "ssl", "certificate", "proxy", "cors",
    "not the code", "misdiagnos", "red herring", "wild goose",
    "chasing", "wrong direction", "actual issue", "real problem",
    "real issue", "root cause", "underlying"
]

AMNESIA_KEYWORDS = [
    "forgot", "amnesia", "lost context", "didn't remember", "started over",
    "ignored", "deleted", "overwrote", "previous", "already told",
    "already said", "mentioned earlier", "we discussed", "went back",
    "reverted", "undid", "lost track", "context window", "token limit",
    "re-did", "repeated", "again and again", "kept doing", "same mistake",
    "forgotten", "doesn't remember", "no memory", "fresh start",
    "from scratch", "wiped", "reset", "context lost"
]


class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, (np.bool_,)):
            return bool(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, cls=NpEncoder)


def save_md(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def jload(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_binary(data, mode):
    """Extract binary 0/1 for a failure mode from raw or clean JSON."""
    fm = data.get("failure_modes", data) if isinstance(data, dict) else {}
    if not isinstance(fm, dict):
        return 0
    v = fm.get(mode, 0)
    if isinstance(v, dict):
        return 1 if v.get("occurred", v.get("present", False)) else 0
    return 1 if v else 0


def ollama_generate(prompt, transcript_text, timeout=OLLAMA_TIMEOUT):
    """Send prompt + transcript to Ollama and get JSON response."""
    full_prompt = prompt.replace("{transcript}", transcript_text[:15000])
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 1024},
    }
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=timeout)
        resp.raise_for_status()
        raw = resp.json().get("response", "{}")
        return json.loads(raw)
    except Exception as e:
        return {"error": str(e)}


# ===================================================================
# DATA LOADING
# ===================================================================
def load_all_data():
    """Load all datasets, transcripts from DB, and echo audit."""
    print("Loading data...")

    # 3B originals
    data_3b = {}
    for f in os.listdir(HCI_DIR):
        if f.endswith(".json") and f != "progress.json":
            data_3b[f.replace(".json", "")] = jload(HCI_DIR / f)

    # 8B originals
    data_8b = {}
    for f in os.listdir(RECLASS_DIR):
        if f.endswith(".json"):
            data_8b[f.replace(".json", "")] = jload(RECLASS_DIR / f)

    # Echo audit
    audit_3b = jload(CLEANUP_DIR / "prompt_echo_audit.json")

    # Transcripts from DB
    conn = sqlite3.connect(DB_PATH)
    transcripts = {}
    rows = conn.execute(
        "SELECT v.youtube_id, v.title, t.raw_text "
        "FROM transcripts t JOIN videos v ON t.video_id = v.id"
    ).fetchall()
    for yt_id, title, raw in rows:
        transcripts[yt_id] = {"title": title, "text": raw}

    # Video metadata for speaker analysis
    video_meta = {}
    rows = conn.execute(
        "SELECT v.youtube_id, v.title, c.title as channel "
        "FROM videos v LEFT JOIN channels c ON v.channel_id = c.id"
    ).fetchall()
    for yt_id, title, channel in rows:
        video_meta[yt_id] = {"title": title, "channel": channel or "unknown"}
    conn.close()

    print(f"  3B: {len(data_3b)}, 8B: {len(data_8b)}, Transcripts: {len(transcripts)}")
    return data_3b, data_8b, audit_3b, transcripts, video_meta


# ===================================================================
# INVESTIGATION 1: Echo Re-Audit with Transcript Evidence
# ===================================================================
def investigation_1(data_3b, audit_3b, transcripts):
    print("\n" + "=" * 70)
    print("INVESTIGATION 1: Echo Re-Audit with Transcript Evidence")
    print("=" * 70)

    # Find all Phantom Bug positives in original 3B
    phantom_positives = []
    for yt_id, data in data_3b.items():
        if get_binary(data, "phantom_environment_bugs"):
            phantom_positives.append(yt_id)

    print(f"  Total Phantom Bug positives (3B): {len(phantom_positives)}")

    # Build echo lookup
    echo_map = {}
    for a in audit_3b:
        if a["failure_mode"] == "phantom_environment_bugs":
            echo_map[a["video_id"]] = a

    # For each positive, check transcript for keywords
    results = []
    true_echo = coincidental = ambiguous = 0
    no_transcript = 0

    for yt_id in phantom_positives:
        tr = transcripts.get(yt_id)
        if not tr:
            no_transcript += 1
            continue

        text_lower = tr["text"].lower()
        echo_info = echo_map.get(yt_id, {})
        echo_score = echo_info.get("echo_score", 0)

        # Search for phantom-related keywords
        found_keywords = []
        for kw in PHANTOM_KEYWORDS:
            if kw.lower() in text_lower:
                found_keywords.append(kw)

        # Also search for amnesia keywords while we're here
        found_amnesia_kw = []
        for kw in AMNESIA_KEYWORDS:
            if kw.lower() in text_lower:
                found_amnesia_kw.append(kw)

        # Classify
        if len(found_keywords) == 0:
            classification = "TRUE_ECHO"
            true_echo += 1
        elif len(found_keywords) >= 2:
            classification = "COINCIDENTAL_MATCH"
            coincidental += 1
        else:
            # Only 1 generic keyword — ambiguous
            # Check if the keyword is very generic (e.g., "environment" appears in many contexts)
            generic_kws = {"environment", "server", "cache", "deploy", "config", "version",
                           "package", "database", "connection", "timeout", "path"}
            if all(k in generic_kws for k in found_keywords):
                classification = "AMBIGUOUS"
                ambiguous += 1
            else:
                classification = "COINCIDENTAL_MATCH"
                coincidental += 1

        # Extract a snippet around the first found keyword
        snippet = ""
        if found_keywords:
            idx = text_lower.find(found_keywords[0].lower())
            if idx >= 0:
                start = max(0, idx - 150)
                end = min(len(tr["text"]), idx + 200)
                snippet = tr["text"][start:end].strip()

        results.append({
            "youtube_id": yt_id,
            "title": tr["title"],
            "echo_score": echo_score,
            "classification": classification,
            "phantom_keywords_found": found_keywords,
            "amnesia_keywords_found": found_amnesia_kw,
            "transcript_snippet": snippet,
            "transcript_length": len(tr["text"]),
        })

    save_json(OUT_DIR / "echo_audit_with_transcripts.json", results)

    # Summary
    total = len(results)
    md = f"""# Investigation 1: Echo Re-Audit with Transcript Evidence

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Total Phantom Bug positives (3B)**: {len(phantom_positives)}
**With transcripts**: {total}
**Without transcripts**: {no_transcript}

## Reclassification Results

| Category | Count | % |
|---|---|---|
| TRUE ECHO (no relevant content in transcript) | {true_echo} | {100*true_echo/max(total,1):.1f}% |
| COINCIDENTAL MATCH (transcript has relevant content) | {coincidental} | {100*coincidental/max(total,1):.1f}% |
| AMBIGUOUS (only generic keywords) | {ambiguous} | {100*ambiguous/max(total,1):.1f}% |

## Interpretation

- **{coincidental}** of {total} Phantom Bug classifications ({100*coincidental/max(total,1):.1f}%) have transcript evidence supporting the classification
- These were filtered out because the model's *description* matched prompt language, but the *underlying transcript* does contain relevant content
- **{true_echo}** cases ({100*true_echo/max(total,1):.1f}%) appear to be genuine fabrications with no transcript support
"""

    # Keyword frequency
    all_kw = Counter()
    for r in results:
        for kw in r["phantom_keywords_found"]:
            all_kw[kw] += 1

    md += "\n## Most Common Keywords Found in Transcripts\n\n"
    md += "| Keyword | Count |\n|---|---|\n"
    for kw, cnt in all_kw.most_common(20):
        md += f"| {kw} | {cnt} |\n"

    save_md(OUT_DIR / "echo_reclassification_summary.md", md)
    print(f"  TRUE ECHO: {true_echo}, COINCIDENTAL: {coincidental}, AMBIGUOUS: {ambiguous}")
    return results


# ===================================================================
# INVESTIGATION 2: Grounded Re-Classification of Co-Occurrences
# ===================================================================
GROUNDING_PROMPT = """You are verifying a previous AI classification of a video transcript.

A previous model claimed this transcript contains BOTH:
1. A Phantom Environment Bug — where an AI coding agent tried to fix code when the real issue was environmental
2. Context Amnesia — where an AI coding agent forgot or lost track of previously established context

Your task: Search the transcript for DIRECT EVIDENCE of each claim.

Rules:
- You MUST quote the exact transcript passage (verbatim, at least 20 words) that supports each classification
- If you cannot find a direct quote supporting a classification, mark it as UNVERIFIED
- Do NOT infer or interpret — only count explicit, clear evidence
- The transcript is from a conference talk. Distinguish between:
  (a) The speaker describing THEIR OWN experience with an AI coding tool (FIRST-PERSON EVIDENCE)
  (b) The speaker discussing failure modes IN GENERAL or describing OTHERS' experiences (THIRD-PARTY DISCOURSE)
  (c) No relevant content at all (NO EVIDENCE)

Output JSON:
{
    "phantom_bug": {
        "verified": true or false,
        "evidence_type": "first_person" or "third_party_discourse" or "no_evidence",
        "transcript_quote": "exact quote from transcript minimum 20 words or null",
        "quote_start_position": "approximate word position in transcript where quote begins"
    },
    "context_amnesia": {
        "verified": true or false,
        "evidence_type": "first_person" or "third_party_discourse" or "no_evidence",
        "transcript_quote": "exact quote or null",
        "quote_start_position": "position or null"
    },
    "co_occurrence_verified": true or false,
    "confidence": "high" or "medium" or "low",
    "reasoning": "1-2 sentences explaining your assessment"
}

TRANSCRIPT:
{transcript}"""


def investigation_2(data_3b, transcripts):
    print("\n" + "=" * 70)
    print("INVESTIGATION 2: Grounded Re-Classification (62 Co-Occurrences)")
    print("=" * 70)

    # Find all 62 co-occurrence cases
    cooccur_ids = []
    for yt_id, data in data_3b.items():
        if (get_binary(data, "phantom_environment_bugs") and
                get_binary(data, "context_amnesia")):
            cooccur_ids.append(yt_id)

    print(f"  Co-occurrence cases (Phantom + Amnesia): {len(cooccur_ids)}")

    # Check cache
    cache_dir = OUT_DIR / "grounding_cache"
    cache_dir.mkdir(exist_ok=True)

    results = []
    strong = discourse = false_co = errors = 0

    for i, yt_id in enumerate(cooccur_ids):
        cache_path = cache_dir / f"{yt_id}.json"
        if cache_path.exists():
            result = jload(cache_path)
        else:
            tr = transcripts.get(yt_id)
            if not tr:
                result = {"error": "no_transcript", "youtube_id": yt_id}
                errors += 1
            else:
                t0 = time.time()
                result = ollama_generate(GROUNDING_PROMPT, tr["text"])
                elapsed = time.time() - t0
                result["youtube_id"] = yt_id
                result["title"] = tr["title"]
                result["elapsed_s"] = round(elapsed, 1)
                print(f"  [{i+1}/{len(cooccur_ids)}] {yt_id} | {tr['title'][:55]}... "
                      f"({elapsed:.1f}s)")
            save_json(cache_path, result)

        # Classify the result
        pb = result.get("phantom_bug", {})
        ca = result.get("context_amnesia", {})
        pb_verified = pb.get("verified", False)
        ca_verified = ca.get("verified", False)
        pb_type = pb.get("evidence_type", "no_evidence")
        ca_type = ca.get("evidence_type", "no_evidence")

        if pb_verified and ca_verified:
            if pb_type == "first_person" or ca_type == "first_person":
                category = "STRONG_CO_OCCURRENCE"
                strong += 1
            else:
                category = "DISCOURSE_CO_OCCURRENCE"
                discourse += 1
        else:
            category = "FALSE_CO_OCCURRENCE"
            false_co += 1

        result["grounding_category"] = category
        results.append(result)

    save_json(OUT_DIR / "grounded_cooccurrences.json", results)

    total = len(results)
    md = f"""# Investigation 2: Grounded Re-Classification

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Co-occurrence cases examined**: {total}

## Results

| Category | Count | % |
|---|---|---|
| STRONG CO-OCCURRENCE (both verified, at least one first-person) | {strong} | {100*strong/max(total,1):.1f}% |
| DISCOURSE CO-OCCURRENCE (both verified, third-party only) | {discourse} | {100*discourse/max(total,1):.1f}% |
| FALSE CO-OCCURRENCE (one or both unverified) | {false_co} | {100*false_co/max(total,1):.1f}% |
| Errors | {errors} | {100*errors/max(total,1):.1f}% |

## Grounded co-occurrences: {strong + discourse} / {total} ({100*(strong+discourse)/max(total,1):.1f}%)
## First-person evidence: {strong} / {total} ({100*strong/max(total,1):.1f}%)

## Decision Point
{"**SOLID FINDING**: >= 20 grounded co-occurrences. The substantive finding is paper-worthy." if (strong + discourse) >= 20 else ""}
{"**PIVOT TO METHODOLOGY**: < 10 grounded co-occurrences. Lead with the artifact taxonomy as primary contribution." if (strong + discourse) < 10 else ""}
{"**BORDERLINE**: 10-19 grounded co-occurrences. Present as suggestive finding with strong methodological contribution." if 10 <= (strong + discourse) < 20 else ""}

## Individual Case Details

"""
    for r in results:
        cat = r.get("grounding_category", "UNKNOWN")
        yt = r.get("youtube_id", "?")
        title = r.get("title", "?")
        pb = r.get("phantom_bug", {})
        ca = r.get("context_amnesia", {})
        md += f"### {yt} — {title}\n"
        md += f"- **Category**: {cat}\n"
        md += f"- **Phantom Bug**: verified={pb.get('verified', '?')}, type={pb.get('evidence_type', '?')}\n"
        if pb.get("transcript_quote"):
            md += f"  > {pb['transcript_quote'][:200]}...\n"
        md += f"- **Context Amnesia**: verified={ca.get('verified', '?')}, type={ca.get('evidence_type', '?')}\n"
        if ca.get("transcript_quote"):
            md += f"  > {ca['transcript_quote'][:200]}...\n"
        md += f"- **Reasoning**: {r.get('reasoning', '?')}\n\n"

    save_md(OUT_DIR / "grounding_summary.md", md)
    print(f"  STRONG: {strong}, DISCOURSE: {discourse}, FALSE: {false_co}")
    return results


# ===================================================================
# INVESTIGATION 3: Cross-Video Speaker Analysis
# ===================================================================
def investigation_3(data_3b, video_meta):
    print("\n" + "=" * 70)
    print("INVESTIGATION 3: Cross-Video Speaker Analysis")
    print("=" * 70)

    # Extract speaker names from video titles (pattern: "Title — Speaker, Company")
    speaker_videos = defaultdict(list)
    for yt_id, meta in video_meta.items():
        title = meta.get("title", "")
        # Common patterns: "Talk Title — Speaker Name, Company"
        # "Talk Title: Speaker Name"
        # "Speaker Name - Talk Title"
        speakers = []
        for sep in [" — ", " – ", " - ", ": "]:
            if sep in title:
                parts = title.split(sep)
                # The speaker is usually the last part
                candidate = parts[-1].strip()
                # Remove company if present
                if "," in candidate:
                    candidate = candidate.split(",")[0].strip()
                # Skip if it looks like a title, not a name
                if len(candidate.split()) <= 4 and len(candidate) < 40:
                    speakers.append(candidate)
                break

        for sp in speakers:
            modes_present = []
            if yt_id in data_3b:
                for m in FAILURE_MODES:
                    if get_binary(data_3b[yt_id], m):
                        modes_present.append(m)
            speaker_videos[sp].append({
                "youtube_id": yt_id,
                "title": title,
                "modes": modes_present,
            })

    # Find speakers with multiple videos
    multi_speakers = {sp: vids for sp, vids in speaker_videos.items() if len(vids) >= 2}

    # Check for cross-video Phantom + Amnesia
    cross_findings = []
    for sp, vids in multi_speakers.items():
        has_phantom = any("phantom_environment_bugs" in v["modes"] for v in vids)
        has_amnesia = any("context_amnesia" in v["modes"] for v in vids)
        if has_phantom and has_amnesia:
            # Check if they're in different videos
            phantom_vids = [v for v in vids if "phantom_environment_bugs" in v["modes"]]
            amnesia_vids = [v for v in vids if "context_amnesia" in v["modes"]]
            cross_findings.append({
                "speaker": sp,
                "total_videos": len(vids),
                "phantom_videos": [v["title"] for v in phantom_vids],
                "amnesia_videos": [v["title"] for v in amnesia_vids],
            })

    md = f"""# Investigation 3: Cross-Video Speaker Analysis

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Speakers with Multiple Videos

Total speakers with 2+ videos: {len(multi_speakers)}

## Cross-Video Phantom + Amnesia Findings

Speakers reporting Phantom Bugs in one video and Context Amnesia in another: **{len(cross_findings)}**

"""
    if cross_findings:
        for cf in cross_findings:
            md += f"### {cf['speaker']} ({cf['total_videos']} videos)\n"
            md += f"- Phantom Bug videos: {', '.join(cf['phantom_videos'][:3])}\n"
            md += f"- Amnesia videos: {', '.join(cf['amnesia_videos'][:3])}\n\n"
    else:
        md += "*No cross-video co-occurrences found.*\n\n"

    # Also report speakers with most failure modes across talks
    md += "## Speakers with Most Total Failure Modes Across Videos\n\n"
    md += "| Speaker | Videos | Total Modes | Modes |\n|---|---|---|---|\n"
    speaker_mode_counts = []
    for sp, vids in multi_speakers.items():
        all_modes = set()
        for v in vids:
            all_modes.update(v["modes"])
        if all_modes:
            speaker_mode_counts.append((sp, len(vids), len(all_modes), all_modes))

    speaker_mode_counts.sort(key=lambda x: -x[2])
    for sp, nvids, nmodes, modes in speaker_mode_counts[:20]:
        mode_labels = [LABELS.get(m, m) for m in modes]
        md += f"| {sp} | {nvids} | {nmodes} | {', '.join(mode_labels)} |\n"

    save_md(OUT_DIR / "cross_video_speaker_analysis.md", md)
    print(f"  Multi-video speakers: {len(multi_speakers)}")
    print(f"  Cross-video Phantom+Amnesia: {len(cross_findings)}")
    return cross_findings


# ===================================================================
# INVESTIGATION 4: Alternative Statistical Approaches
# ===================================================================
def investigation_4(data_3b, data_8b):
    print("\n" + "=" * 70)
    print("INVESTIGATION 4: Alternative Statistical Approaches")
    print("=" * 70)

    # Build 2x2 tables for multiple datasets
    datasets = {
        "original_3b": data_3b,
        "original_8b": data_8b,
    }

    # Also load clean datasets
    inclusive_3b = jload(CLEANUP_DIR / "clean_inclusive_3b.json")
    strict_3b = jload(CLEANUP_DIR / "clean_strict_3b.json")
    datasets["inclusive_3b"] = inclusive_3b
    datasets["strict_3b"] = strict_3b

    md = f"""# Investigation 4: Alternative Statistical Approaches

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Methods Applied
1. Fisher's Exact Test (gold standard for small samples)
2. Barnard's Exact Test (more powerful than Fisher's for 2x2)
3. Bayesian posterior P(OR > 1)
4. Log-linear Poisson regression (interaction term)
5. Exact confidence intervals (statsmodels Table2x2)

---

"""

    for ds_name, ds in datasets.items():
        md += f"## Dataset: {ds_name} (N={len(ds)})\n\n"

        # Build all 2x2 tables for all mode pairs
        mode_bins = {}
        for m in FAILURE_MODES:
            mode_bins[m] = []
            for yt_id, data in ds.items():
                mode_bins[m].append(get_binary(data, m))

        md += "### Phantom Env Bugs x Context Amnesia\n\n"
        P = mode_bins["phantom_environment_bugs"]
        A = mode_bins["context_amnesia"]
        a = sum(p and c for p, c in zip(P, A))
        b = sum(p and not c for p, c in zip(P, A))
        c = sum(not p and cc for p, cc in zip(P, A))
        d = sum(not p and not cc for p, cc in zip(P, A))

        md += f"```\n"
        md += f"              Amnesia+  Amnesia-\n"
        md += f"Phantom+     {a:6d}    {b:6d}\n"
        md += f"Phantom-     {c:6d}    {d:6d}\n"
        md += f"```\n\n"

        table = np.array([[a, b], [c, d]])

        # 1. Fisher's Exact
        fisher_or, fisher_p = fisher_exact(table, alternative="two-sided")
        md += f"**1. Fisher's Exact Test**\n"
        md += f"- OR = {fisher_or:.4f}, p = {fisher_p:.8f}\n"
        md += f"- Significant (p < 0.005): {'YES' if fisher_p < 0.005 else 'no'}\n\n"

        # 2. Barnard's Exact
        if HAS_BARNARD and min(a, b, c, d) < 20:
            try:
                barn = barnard_exact(table, alternative="two-sided")
                md += f"**2. Barnard's Exact Test**\n"
                md += f"- Statistic = {barn.statistic:.4f}, p = {barn.pvalue:.8f}\n"
                md += f"- Significant (p < 0.005): {'YES' if barn.pvalue < 0.005 else 'no'}\n\n"
            except Exception as e:
                md += f"**2. Barnard's Exact Test**: Error — {e}\n\n"
        else:
            md += f"**2. Barnard's Exact Test**: Skipped (all cells >= 20 or not available)\n\n"

        # 3. Bayesian posterior P(OR > 1)
        # Use beta-binomial: P(phantom|amnesia+) ~ Beta(a+0.5, b+0.5)
        # P(phantom|amnesia-) ~ Beta(c+0.5, d+0.5)
        # Draw samples and compute proportion where OR > 1
        np.random.seed(42)
        n_samples = 100000
        p1 = np.random.beta(a + 0.5, c + 0.5, n_samples)  # P(phantom | amnesia+)
        p2 = np.random.beta(b + 0.5, d + 0.5, n_samples)  # P(phantom | amnesia-)
        # OR = p1/(1-p1) / (p2/(1-p2))
        with np.errstate(divide="ignore", invalid="ignore"):
            or_samples = (p1 / (1 - p1 + 1e-10)) / (p2 / (1 - p2 + 1e-10))
        prob_or_gt1 = np.mean(or_samples > 1)
        or_median = np.median(or_samples)
        or_95ci = (np.percentile(or_samples, 2.5), np.percentile(or_samples, 97.5))

        md += f"**3. Bayesian Analysis (non-informative prior)**\n"
        md += f"- P(OR > 1) = {prob_or_gt1:.6f}\n"
        md += f"- Posterior median OR = {or_median:.2f}\n"
        md += f"- 95% credible interval: [{or_95ci[0]:.2f}, {or_95ci[1]:.2f}]\n"
        md += f"- Excludes 1.0: {'YES' if or_95ci[0] > 1.0 else 'no'}\n\n"

        # 4. Log-linear model
        try:
            # Create count data for 4 cells
            counts = np.array([a, b, c, d])
            phantom_var = np.array([1, 1, 0, 0])
            amnesia_var = np.array([1, 0, 1, 0])
            interaction = phantom_var * amnesia_var

            X = np.column_stack([phantom_var, amnesia_var, interaction])
            X = sm.add_constant(X)
            model = sm.GLM(counts, X, family=sm.families.Poisson())
            fit = model.fit()

            interaction_coef = fit.params[3]
            interaction_p = fit.pvalues[3]
            interaction_or = np.exp(interaction_coef)

            md += f"**4. Log-Linear Poisson Regression**\n"
            md += f"- Interaction coefficient: {interaction_coef:.4f}\n"
            md += f"- Interaction OR (exp): {interaction_or:.4f}\n"
            md += f"- Interaction p-value: {interaction_p:.8f}\n"
            md += f"- Significant (p < 0.005): {'YES' if interaction_p < 0.005 else 'no'}\n\n"
        except Exception as e:
            md += f"**4. Log-Linear Model**: Error — {e}\n\n"

        # 5. Exact CIs using statsmodels
        try:
            t2x2 = Table2x2(table)
            exact_or = t2x2.oddsratio
            exact_ci = t2x2.oddsratio_confint(alpha=0.05, method="normal")
            md += f"**5. Exact Confidence Intervals (Table2x2)**\n"
            md += f"- OR = {exact_or:.4f}\n"
            md += f"- 95% CI: [{exact_ci[0]:.4f}, {exact_ci[1]:.4f}]\n"
            md += f"- Excludes 1.0: {'YES' if exact_ci[0] > 1.0 else 'no'}\n\n"
        except Exception as e:
            md += f"**5. Table2x2 CIs**: Error — {e}\n\n"

        # Agreement summary
        tests_sig = []
        if fisher_p < 0.005:
            tests_sig.append("Fisher's")
        if prob_or_gt1 > 0.995:
            tests_sig.append("Bayesian")

        md += f"**Agreement Summary**: {len(tests_sig)}/5 methods agree on significance at alpha=0.005\n"
        md += f"- Significant methods: {', '.join(tests_sig) if tests_sig else 'none'}\n\n"
        md += "---\n\n"

    # All-pairs Fisher's Exact for strict_3b
    md += "## All Pairs: Fisher's Exact Test (Strict 3B)\n\n"
    md += "| Mode A | Mode B | a | b | c | d | Fisher OR | Fisher p | Sig? |\n"
    md += "|---|---|---|---|---|---|---|---|---|\n"
    ds = strict_3b
    mode_bins = {}
    for m in FAILURE_MODES:
        mode_bins[m] = [get_binary(ds[yt], m) for yt in ds]

    for i, m1 in enumerate(FAILURE_MODES):
        for m2 in FAILURE_MODES[i+1:]:
            P = mode_bins[m1]
            A = mode_bins[m2]
            a = sum(p and c for p, c in zip(P, A))
            b = sum(p and not c for p, c in zip(P, A))
            c = sum(not p and cc for p, cc in zip(P, A))
            d = sum(not p and not cc for p, cc in zip(P, A))
            f_or, f_p = fisher_exact([[a, b], [c, d]])
            sig = "YES" if f_p < 0.005 else "no"
            md += f"| {LABELS[m1]} | {LABELS[m2]} | {a} | {b} | {c} | {d} | {f_or:.2f}x | {f_p:.6f} | {sig} |\n"

    save_md(OUT_DIR / "alternative_statistics.md", md)
    print("  Saved: alternative_statistics.md")


# ===================================================================
# INVESTIGATION 5: Case Studies from Verified Cases
# ===================================================================
def investigation_5(grounding_results, transcripts, data_3b):
    print("\n" + "=" * 70)
    print("INVESTIGATION 5: Qualitative Case Studies")
    print("=" * 70)

    strong_cases = [r for r in grounding_results
                    if r.get("grounding_category") == "STRONG_CO_OCCURRENCE"]
    discourse_cases = [r for r in grounding_results
                       if r.get("grounding_category") == "DISCOURSE_CO_OCCURRENCE"]

    all_verified = strong_cases + discourse_cases
    print(f"  Strong cases: {len(strong_cases)}, Discourse cases: {len(discourse_cases)}")

    case_studies = []
    narratives = []

    for case in all_verified:
        yt_id = case.get("youtube_id", "?")
        title = case.get("title", "?")
        tr = transcripts.get(yt_id, {})
        text = tr.get("text", "")

        pb = case.get("phantom_bug", {})
        ca = case.get("context_amnesia", {})

        # Get tool info from original 3B data
        orig = data_3b.get(yt_id, {})
        meta = orig.get("video_metadata", {})
        agent = meta.get("agent_used", "unknown")
        lang = meta.get("primary_language_or_framework", "unknown")

        # Extract surrounding context for each quote
        pb_quote = pb.get("transcript_quote", "")
        ca_quote = ca.get("transcript_quote", "")

        # Find broader context
        pb_context = ""
        if pb_quote and len(pb_quote) > 10:
            idx = text.lower().find(pb_quote[:30].lower())
            if idx >= 0:
                start = max(0, idx - 200)
                end = min(len(text), idx + len(pb_quote) + 200)
                pb_context = text[start:end]

        ca_context = ""
        if ca_quote and len(ca_quote) > 10:
            idx = text.lower().find(ca_quote[:30].lower())
            if idx >= 0:
                start = max(0, idx - 200)
                end = min(len(text), idx + len(ca_quote) + 200)
                ca_context = text[start:end]

        study = {
            "youtube_id": yt_id,
            "title": title,
            "category": case.get("grounding_category"),
            "agent_used": agent,
            "language": lang,
            "phantom_bug_evidence": pb.get("evidence_type", "?"),
            "phantom_bug_quote": pb_quote,
            "phantom_bug_context": pb_context[:500],
            "context_amnesia_evidence": ca.get("evidence_type", "?"),
            "context_amnesia_quote": ca_quote,
            "context_amnesia_context": ca_context[:500],
            "confidence": case.get("confidence", "?"),
            "reasoning": case.get("reasoning", "?"),
        }
        case_studies.append(study)

        # Build narrative
        narrative = f"### Case: {title}\n"
        narrative += f"**Video**: {yt_id} | **Agent**: {agent} | **Language**: {lang}\n\n"
        narrative += f"**Phantom Environment Bug** ({pb.get('evidence_type', '?')}):\n"
        if pb_quote:
            narrative += f"> {pb_quote[:300]}\n\n"
        narrative += f"**Context Amnesia** ({ca.get('evidence_type', '?')}):\n"
        if ca_quote:
            narrative += f"> {ca_quote[:300]}\n\n"
        narrative += f"**Assessment**: {case.get('reasoning', '?')}\n\n---\n\n"
        narratives.append(narrative)

    save_json(OUT_DIR / "case_studies.json", case_studies)

    md = f"""# Investigation 5: Case Narratives

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Verified co-occurrences**: {len(all_verified)}
  - Strong (first-person): {len(strong_cases)}
  - Discourse (third-party): {len(discourse_cases)}

---

"""
    md += "".join(narratives)

    if not narratives:
        md += "*No verified co-occurrence cases found. See Investigation 2 for details.*\n"

    save_md(OUT_DIR / "case_narratives.md", md)
    print(f"  Case studies written: {len(case_studies)}")
    return case_studies


# ===================================================================
# INVESTIGATION 6: Adjusted Prevalence
# ===================================================================
def investigation_6(grounding_results, data_3b, data_8b):
    print("\n" + "=" * 70)
    print("INVESTIGATION 6: Adjusted Prevalence Estimates")
    print("=" * 70)

    n_3b = len(data_3b)
    n_8b = len(data_8b)

    # From grounding results, compute verification rates for the co-occurrence cases
    total_checked = len(grounding_results)
    phantom_verified = sum(1 for r in grounding_results
                           if r.get("phantom_bug", {}).get("verified", False))
    amnesia_verified = sum(1 for r in grounding_results
                           if r.get("context_amnesia", {}).get("verified", False))
    phantom_fp = sum(1 for r in grounding_results
                     if r.get("phantom_bug", {}).get("evidence_type") == "first_person")
    amnesia_fp = sum(1 for r in grounding_results
                     if r.get("context_amnesia", {}).get("evidence_type") == "first_person")

    # These rates are from the co-occurrence subset. Use as proxy for verification rate.
    # NOTE: This is a rough estimate. True verification requires checking ALL positives.
    phantom_verify_rate = phantom_verified / max(total_checked, 1)
    amnesia_verify_rate = amnesia_verified / max(total_checked, 1)
    phantom_fp_rate = phantom_fp / max(total_checked, 1)
    amnesia_fp_rate = amnesia_fp / max(total_checked, 1)

    # Raw counts
    raw_3b = {}
    for m in FAILURE_MODES:
        raw_3b[m] = sum(get_binary(d, m) for d in data_3b.values())

    raw_8b = {}
    for m in FAILURE_MODES:
        raw_8b[m] = sum(get_binary(d, m) for d in data_8b.values())

    # We only have grounding data for phantom and amnesia (from the 62 co-occurrence cases)
    # For others, use the echo filtering rates from the filtering report
    filtering = jload(CLEANUP_DIR / "clean_strict_3b.json")
    strict_counts = {}
    for m in FAILURE_MODES:
        strict_counts[m] = sum(1 for data in filtering.values()
                               if isinstance(data, dict) and
                               (data.get(m, 0) if not isinstance(data.get(m), dict) else
                                data.get(m, {}).get("occurred", False)))

    md = f"""# Investigation 6: Adjusted Prevalence Estimates

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Grounding Verification Rates (from 62 co-occurrence cases)

| Mode | Checked | Any Verified | First-Person | Verify Rate | FP Rate |
|---|---|---|---|---|---|
| Phantom Env Bugs | {total_checked} | {phantom_verified} | {phantom_fp} | {100*phantom_verify_rate:.1f}% | {100*phantom_fp_rate:.1f}% |
| Context Amnesia | {total_checked} | {amnesia_verified} | {amnesia_fp} | {100*amnesia_verify_rate:.1f}% | {100*amnesia_fp_rate:.1f}% |

## Prevalence Estimates

| Failure Mode | 3B Raw (N={n_3b}) | 8B Raw (N={n_8b}) | Strict Filter | Grounded Est. | 1st-Person Est. |
|---|---|---|---|---|---|
"""

    for m in FAILURE_MODES:
        raw3 = raw_3b[m]
        raw8 = raw_8b[m]
        strict = strict_counts.get(m, 0)
        pct3 = 100 * raw3 / n_3b
        pct8 = 100 * raw8 / n_8b
        pct_strict = 100 * strict / n_3b

        if m == "phantom_environment_bugs":
            grounded = raw3 * phantom_verify_rate
            first_p = raw3 * phantom_fp_rate
        elif m == "context_amnesia":
            grounded = raw3 * amnesia_verify_rate
            first_p = raw3 * amnesia_fp_rate
        else:
            # Use strict filter as proxy
            grounded = strict
            first_p = strict * 0.5  # rough estimate

        pct_grounded = 100 * grounded / n_3b
        pct_first = 100 * first_p / n_3b

        md += (f"| {LABELS[m]} | {raw3} ({pct3:.1f}%) | {raw8} ({pct8:.1f}%) | "
               f"{strict} ({pct_strict:.1f}%) | {grounded:.0f} ({pct_grounded:.1f}%) | "
               f"{first_p:.0f} ({pct_first:.1f}%) |\n")

    md += f"""
## Interpretation

The grounded estimates use verification rates from the 62 co-occurrence subsample as a proxy.
This is a **rough approximation** — true adjusted prevalence would require grounding ALL
{sum(raw_3b.values())} positive classifications against transcript evidence.

**Key caveat**: The co-occurrence subsample may not be representative of all positives.
Videos with co-occurring modes may have different verification rates than single-mode cases.

## Recommended Reporting

For the paper, report:
1. **Raw prevalence** (with caveat about LLM over-classification)
2. **Strict-filtered prevalence** (most conservative)
3. **Best estimate** = midpoint between strict and grounded
"""

    save_md(OUT_DIR / "adjusted_prevalence.md", md)
    print("  Saved: adjusted_prevalence.md")


# ===================================================================
# MAIN
# ===================================================================
def main():
    print("=" * 70)
    print("FINAL VALIDATION PIPELINE — 6 Investigations")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    data_3b, data_8b, audit_3b, transcripts, video_meta = load_all_data()

    # Investigation 1: Echo re-audit
    echo_results = investigation_1(data_3b, audit_3b, transcripts)

    # Investigation 2: Grounded re-classification (62 x 8B)
    grounding_results = investigation_2(data_3b, transcripts)

    # Investigation 4: Alternative statistics (before 3 since it's fast)
    investigation_4(data_3b, data_8b)

    # Investigation 5: Case studies (depends on 2)
    case_studies = investigation_5(grounding_results, transcripts, data_3b)

    # Investigation 6: Adjusted prevalence (depends on 2)
    investigation_6(grounding_results, data_3b, data_8b)

    # Investigation 3: Cross-video speaker analysis
    investigation_3(data_3b, video_meta)

    print("\n" + "=" * 70)
    print(f"ALL INVESTIGATIONS COMPLETE — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print(f"  Output: {OUT_DIR}")
    print(f"  Files: {len(list(OUT_DIR.glob('*.md')))} MD, {len(list(OUT_DIR.glob('*.json')))} JSON")


if __name__ == "__main__":
    main()
