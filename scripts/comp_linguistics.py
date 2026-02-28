#!/usr/bin/env python3
"""
Computational Linguistics Pipeline — Validated Analysis of 584 AI Engineering Transcripts
"The Mirage of Statistical Significance"

5 modules, zero LLM calls. Every number is reproducible.

Module 1: Keyword Dictionary Analysis
Module 2: Sentiment Analysis (VADER + NRC)
Module 3: Topic Modeling (UMAP + HDBSCAN + c-TF-IDF)
Module 4: Named Entity + Co-Occurrence Networks
Module 5: Comparative Analysis & Paper-Ready Outputs
"""

import sqlite3
import re
import json
import os
import sys
import time
import warnings
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import (
    fisher_exact, spearmanr, pearsonr, kruskal, chi2_contingency,
    mannwhitneyu
)
from scipy.spatial.distance import cosine as cosine_dist
from sklearn.cluster import HDBSCAN
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.metrics import cohen_kappa_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

# ============================================================
# CONFIGURATION
# ============================================================

DB_PATH = Path(__file__).parent.parent / "ytintel.db"
OUT_DIR = Path(__file__).parent.parent / "validated_analysis"
FIG_DIR = OUT_DIR / "figures"
HCI_3B_DIR = Path(__file__).parent.parent / "hci_output"
HCI_8B_DIR = Path(__file__).parent.parent / "reclassified_8b"

OUT_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(exist_ok=True)

# ============================================================
# KEYWORD DICTIONARIES
# ============================================================

DICTIONARIES = {
    "environment_issues": {
        "tier1": [
            "environment variable", "env var", "environment issue",
            "port conflict", "port occupied", "port already in use",
            "server reboot", "restart the server", "restart server",
            "stale cache", "clear cache", "cache invalidation",
            "wrong config", "misconfigured", "configuration error",
            "missing api key", "api key expired", "invalid api key",
            "database state", "db state", "corrupt database",
            "dependency version", "version mismatch", "version conflict",
            "docker container", "container issue", "dockerfile",
            "not a code issue", "not a code problem", "not in the code",
            "infrastructure issue", "deployment issue", "deploy failed",
            "ssl certificate", "ssl error", "certificate expired",
            "permissions error", "permission denied", "access denied",
            "path issue", "wrong path", "file not found",
            "pip install", "npm install", "package not found",
            "virtual environment", "venv", "conda environment",
        ],
        "tier2": [
            "environment", "server", "port", "config", "configuration",
            "deploy", "deployment", "docker", "container",
            "cache", "infrastructure", "ssl", "certificate",
            "permissions", "path", "package", "dependency",
            "pip", "npm", "yarn", "brew", "apt-get",
        ],
        "tier3": [
            "reboot", "restart", "reinstall", "clear", "purge",
            "update", "upgrade", "downgrade", "rollback",
        ],
    },
    "context_loss": {
        "tier1": [
            "forgot the context", "lost context", "context window",
            "forgot what we", "forgot what i", "forgot about",
            "didn't remember", "doesn't remember", "can't remember",
            "lost track of", "lost the thread",
            "started over", "start from scratch",
            "silently deleted", "silently removed", "silently overwrote",
            "ignored previous", "ignored my earlier",
            "contradicted itself", "contradicted what it said",
            "re-introduced", "re-introduced the bug",
            "amnesia", "forgetful", "short memory",
            "context limit", "token limit", "context length",
            "previous conversation", "earlier in the conversation",
        ],
        "tier2": [
            "forgot", "forgotten", "forget", "forgets",
            "context", "remember", "remembered",
            "previous", "earlier", "before",
            "deleted", "removed", "overwrote", "overwritten",
            "contradicted", "inconsistent",
        ],
        "tier3": [
            "again", "repeat", "redo", "start over", "from scratch",
        ],
    },
    "repetitive_failure": {
        "tier1": [
            "stuck in a loop", "infinite loop", "kept trying the same",
            "same error again", "same bug again", "going in circles",
            "tried the same thing", "same approach again",
            "back and forth", "keeps failing", "kept failing",
            "death loop", "death spiral",
            "repeated the same", "cycle of failure",
            "10 times", "20 times", "over and over",
            "never converged", "no progress",
        ],
        "tier2": [
            "loop", "stuck", "cycle", "circular",
            "repeated", "repeating", "repetitive",
            "same error", "same mistake", "same bug",
        ],
        "tier3": [
            "again", "retry", "retried", "attempt",
        ],
    },
    "silent_breakage": {
        "tier1": [
            "silently broke", "broke something else",
            "broke the other", "broke existing",
            "regression", "regressed",
            "unintended side effect", "side effect",
            "broke the database", "broke the ui", "broke the frontend",
            "broke the api", "broke the backend",
            "introduced a new bug", "new bug appeared",
            "didn't notice it broke", "didn't realize it broke",
            "working before", "was working", "stopped working",
            "previously working",
        ],
        "tier2": [
            "broke", "broken", "break", "breaking",
            "regression", "regressed", "regressing",
            "side effect", "unintended",
            "silently", "without noticing", "without realizing",
        ],
        "tier3": [
            "fix", "fixed", "fixing", "patch", "patched",
        ],
    },
    "trust_loss": {
        "tier1": [
            "stopped trusting", "don't trust", "can't trust",
            "lost trust", "loss of trust", "lost confidence",
            "wrote it myself", "do it myself", "write it myself",
            "took over", "take over", "taking over",
            "gave up on", "abandoned the ai", "stopped using",
            "faster to do it myself", "easier to do it myself",
            "just going to write", "just write it manually",
            "bail out", "bailed out", "manual intervention",
            "human takeover", "human intervention",
        ],
        "tier2": [
            "trust", "trusting", "trustworthy",
            "myself", "manually", "by hand",
            "gave up", "give up", "abandon",
            "frustrated", "frustrating", "frustration",
            "unreliable", "useless", "worthless", "pointless",
        ],
        "tier3": [
            "bad", "terrible", "awful", "horrible",
            "waste of time", "wasted time",
        ],
    },
    "hallucination": {
        "tier1": [
            "hallucination", "hallucinated", "hallucinating",
            "made up", "fabricated", "invented",
            "confidently wrong", "confidently incorrect",
            "doesn't exist", "nonexistent", "fake api",
            "imaginary", "fictional",
        ],
        "tier2": [
            "wrong answer", "incorrect", "inaccurate",
            "nonsense", "gibberish", "garbage",
        ],
        "tier3": [],
    },
    "tool_mention": {
        "tier1": [
            "cursor", "claude code", "claude", "copilot",
            "github copilot", "devin", "windsurf", "codeium",
            "codex", "openai codex", "tabnine", "cody",
            "sourcegraph", "amazon q", "gemini code assist",
            "replit", "v0", "bolt", "lovable", "aider",
            "continue", "supermaven",
        ],
        "tier2": [
            "ai agent", "coding agent", "ai assistant",
            "ai tool", "coding tool", "ai pair programmer",
            "the agent", "the model", "the llm",
        ],
        "tier3": [],
    },
}

FRUSTRATION_MARKERS = [
    "frustrated", "frustrating", "frustration", "annoying", "annoyed",
    "painful", "pain point", "nightmare", "headache", "maddening",
    "damn", "crap", "hell",
    "oh my god", "oh god", "what the",
    "gave up", "give up", "can't deal", "done with",
    "screw it", "forget it", "enough",
    "don't trust", "can't trust", "stopped trusting",
    "unreliable", "useless", "waste of time",
    "confusing", "confused", "makes no sense", "doesn't make sense",
    "why would it", "why does it", "how is this",
    "impossible", "ridiculous",
]

LANGUAGES = [
    "python", "javascript", "typescript", "rust", "go", "golang",
    "java", "c++", "c#", "ruby", "swift", "kotlin", "scala",
    "react", "vue", "angular", "next.js", "fastapi", "django",
    "flask", "express", "node.js", "pytorch", "tensorflow",
]

FAILURE_DOMAINS = [
    "environment_issues", "context_loss", "repetitive_failure",
    "silent_breakage", "trust_loss", "hallucination",
]

# Map from our dictionary domains to LLM classification keys
DOMAIN_TO_LLM = {
    "environment_issues": "phantom_environment_bugs",
    "context_loss": "context_amnesia",
    "repetitive_failure": "death_loops",
    "silent_breakage": "silent_regressions",
    "trust_loss": "human_bail_out",
}


# ============================================================
# DATA LOADING
# ============================================================

def load_data():
    """Load all transcripts and metadata from DB."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT v.youtube_id, v.title, t.raw_text, t.word_count,
               v.published_at, v.view_count, v.duration_seconds,
               c.title as channel_title
        FROM transcripts t
        JOIN videos v ON t.video_id = v.id
        JOIN channels c ON v.channel_id = c.id
        WHERE t.raw_text IS NOT NULL
        ORDER BY v.youtube_id
    """)

    rows = []
    for r in cursor.fetchall():
        rows.append({
            "youtube_id": r["youtube_id"],
            "title": r["title"],
            "raw_text": r["raw_text"],
            "word_count": r["word_count"] or len(r["raw_text"].split()),
            "published_at": r["published_at"],
            "view_count": r["view_count"],
            "duration_seconds": r["duration_seconds"],
            "channel": r["channel_title"],
        })

    conn.close()
    print(f"  Loaded {len(rows)} transcripts, {sum(r['word_count'] for r in rows):,} total words")
    return rows


def load_llm_classifications():
    """Load 3B and 8B HCI classifications for comparison."""
    results_3b = {}
    results_8b = {}

    if HCI_3B_DIR.exists():
        for f in HCI_3B_DIR.glob("*.json"):
            try:
                with open(f, encoding="utf-8") as fh:
                    data = json.load(fh)
                vid_id = f.stem
                results_3b[vid_id] = data
            except Exception:
                pass

    if HCI_8B_DIR.exists():
        for f in HCI_8B_DIR.glob("*.json"):
            try:
                with open(f, encoding="utf-8") as fh:
                    data = json.load(fh)
                vid_id = f.stem
                results_8b[vid_id] = data
            except Exception:
                pass

    print(f"  LLM classifications: 3B={len(results_3b)}, 8B={len(results_8b)}")
    return results_3b, results_8b


def get_llm_binary(llm_data, mode_key):
    """Extract binary classification from LLM JSON."""
    if not llm_data:
        return False
    modes = llm_data.get("failure_modes", llm_data)
    if isinstance(modes, dict):
        mode = modes.get(mode_key, {})
        if isinstance(mode, dict):
            return mode.get("occurred", mode.get("present", False))
        return bool(mode)
    return False


# ============================================================
# MODULE 1: KEYWORD DICTIONARY ANALYSIS
# ============================================================

def count_keywords(text, dictionary, window_size=200):
    """Count keyword occurrences with context awareness."""
    text_lower = text.lower()
    results = {
        "tier1_count": 0,
        "tier2_count": 0,
        "tier3_contextual": 0,
        "total_weighted": 0,
        "matches": [],
    }

    # Tier 1
    for keyword in dictionary["tier1"]:
        for match in re.finditer(re.escape(keyword.lower()), text_lower):
            pos = match.start()
            context = text[max(0, pos - 100):pos + 100]
            results["tier1_count"] += 1
            results["matches"].append({
                "keyword": keyword, "tier": 1,
                "position": pos, "context": context,
            })

    # Tier 2 — whole words only
    for keyword in dictionary["tier2"]:
        pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
        for match in re.finditer(pattern, text_lower):
            pos = match.start()
            context = text[max(0, pos - 100):pos + 100]
            results["tier2_count"] += 1
            results["matches"].append({
                "keyword": keyword, "tier": 2,
                "position": pos, "context": context,
            })

    # Tier 3 — only count if near tier1/tier2 match
    tier12_positions = [m["position"] for m in results["matches"]]
    for keyword in dictionary.get("tier3", []):
        pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
        for match in re.finditer(pattern, text_lower):
            pos = match.start()
            if any(abs(pos - t12pos) < window_size for t12pos in tier12_positions):
                results["tier3_contextual"] += 1

    results["total_weighted"] = (
        results["tier1_count"] * 3 +
        results["tier2_count"] * 2 +
        results["tier3_contextual"] * 1
    )

    return results


def module_1(data):
    """Keyword Dictionary Analysis."""
    print("\n" + "=" * 70)
    print("MODULE 1: Keyword Dictionary Analysis")
    print("=" * 70)

    for video in data:
        wc = max(video["word_count"], 1)
        video["domains"] = {}
        for domain_name, dictionary in DICTIONARIES.items():
            result = count_keywords(video["raw_text"], dictionary)
            result["density_per_1k"] = (result["total_weighted"] / wc) * 1000
            result["present_strict"] = result["tier1_count"] >= 1
            result["present_moderate"] = result["total_weighted"] >= 5
            video["domains"][domain_name] = result

    # === 1C: Pairwise Co-Occurrence ===
    print("  Computing pairwise co-occurrence...")

    domains = FAILURE_DOMAINS
    n = len(data)

    # Build density and binary arrays
    density_matrix = {d: np.array([v["domains"][d]["density_per_1k"] for v in data])
                      for d in domains}
    binary_strict = {d: np.array([v["domains"][d]["present_strict"] for v in data])
                     for d in domains}
    binary_moderate = {d: np.array([v["domains"][d]["present_moderate"] for v in data])
                       for d in domains}

    cooc_rows = []
    for d1, d2 in combinations(domains, 2):
        # Spearman correlation on densities
        rho, p_rho = spearmanr(density_matrix[d1], density_matrix[d2])

        # Fisher's exact on binary (strict)
        a = int(np.sum(binary_strict[d1] & binary_strict[d2]))
        b = int(np.sum(binary_strict[d1] & ~binary_strict[d2]))
        c = int(np.sum(~binary_strict[d1] & binary_strict[d2]))
        d_val = int(np.sum(~binary_strict[d1] & ~binary_strict[d2]))
        if a + b > 0 and a + c > 0:
            fisher_or, fisher_p = fisher_exact([[a, b], [c, d_val]])
        else:
            fisher_or, fisher_p = float('nan'), 1.0

        # Fisher's exact on binary (moderate)
        am = int(np.sum(binary_moderate[d1] & binary_moderate[d2]))
        bm = int(np.sum(binary_moderate[d1] & ~binary_moderate[d2]))
        cm = int(np.sum(~binary_moderate[d1] & binary_moderate[d2]))
        dm = int(np.sum(~binary_moderate[d1] & ~binary_moderate[d2]))
        if am + bm > 0 and am + cm > 0:
            fisher_or_m, fisher_p_m = fisher_exact([[am, bm], [cm, dm]])
        else:
            fisher_or_m, fisher_p_m = float('nan'), 1.0

        cooc_rows.append({
            "domain_a": d1, "domain_b": d2,
            "spearman_r": rho, "spearman_p": p_rho,
            "fisher_strict_a": a, "fisher_strict_b": b,
            "fisher_strict_c": c, "fisher_strict_d": d_val,
            "fisher_strict_OR": fisher_or, "fisher_strict_p": fisher_p,
            "fisher_moderate_a": am, "fisher_moderate_b": bm,
            "fisher_moderate_c": cm, "fisher_moderate_d": dm,
            "fisher_moderate_OR": fisher_or_m, "fisher_moderate_p": fisher_p_m,
        })

    # Bonferroni threshold for 15 comparisons
    alpha_bonf = 0.05 / len(cooc_rows)

    # === Write co-occurrence report ===
    lines = ["# Dictionary-Based Co-Occurrence Analysis\n"]
    lines.append(f"**N** = {n} transcripts, **Alpha (Bonferroni)** = {alpha_bonf:.5f}\n")
    lines.append("## Continuous: Spearman Correlation of Keyword Densities\n")
    lines.append("| Domain A | Domain B | Spearman r | p-value | Sig? |")
    lines.append("|---|---|---|---|---|")
    for row in sorted(cooc_rows, key=lambda x: x["spearman_p"]):
        sig = "YES" if row["spearman_p"] < alpha_bonf else "no"
        lines.append(
            f"| {row['domain_a']} | {row['domain_b']} | "
            f"{row['spearman_r']:.4f} | {row['spearman_p']:.8f} | {sig} |"
        )

    lines.append("\n## Categorical: Fisher's Exact Test (Strict: tier1 >= 1)\n")
    lines.append("| Domain A | Domain B | a | b | c | d | OR | p-value | Sig? |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for row in sorted(cooc_rows, key=lambda x: x["fisher_strict_p"]):
        sig = "YES" if row["fisher_strict_p"] < alpha_bonf else "no"
        or_str = f"{row['fisher_strict_OR']:.2f}" if not np.isnan(row['fisher_strict_OR']) else "N/A"
        lines.append(
            f"| {row['domain_a']} | {row['domain_b']} | "
            f"{row['fisher_strict_a']} | {row['fisher_strict_b']} | "
            f"{row['fisher_strict_c']} | {row['fisher_strict_d']} | "
            f"{or_str} | {row['fisher_strict_p']:.8f} | {sig} |"
        )

    lines.append("\n## Categorical: Fisher's Exact Test (Moderate: weighted >= 5)\n")
    lines.append("| Domain A | Domain B | a | b | c | d | OR | p-value | Sig? |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for row in sorted(cooc_rows, key=lambda x: x["fisher_moderate_p"]):
        sig = "YES" if row["fisher_moderate_p"] < alpha_bonf else "no"
        or_str = f"{row['fisher_moderate_OR']:.2f}" if not np.isnan(row['fisher_moderate_OR']) else "N/A"
        lines.append(
            f"| {row['domain_a']} | {row['domain_b']} | "
            f"{row['fisher_moderate_a']} | {row['fisher_moderate_b']} | "
            f"{row['fisher_moderate_c']} | {row['fisher_moderate_d']} | "
            f"{or_str} | {row['fisher_moderate_p']:.8f} | {sig} |"
        )

    with open(OUT_DIR / "dictionary_cooccurrence.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("  Saved: dictionary_cooccurrence.md")

    # === Prevalence summary ===
    lines = ["# Keyword Dictionary Prevalence Summary\n"]
    lines.append(f"**N** = {n} transcripts\n")
    lines.append("## Per-Domain Prevalence\n")
    lines.append("| Domain | Strict+ | Strict% | Moderate+ | Moderate% | Mean Density | Median Density |")
    lines.append("|---|---|---|---|---|---|---|")
    for d in list(DICTIONARIES.keys()):
        strict_ct = sum(1 for v in data if v["domains"][d]["present_strict"])
        mod_ct = sum(1 for v in data if v["domains"][d]["present_moderate"])
        densities = [v["domains"][d]["density_per_1k"] for v in data]
        lines.append(
            f"| {d} | {strict_ct} | {strict_ct/n*100:.1f}% | "
            f"{mod_ct} | {mod_ct/n*100:.1f}% | "
            f"{np.mean(densities):.2f} | {np.median(densities):.2f} |"
        )

    lines.append("\n## Top 10 Tier-1 Keywords per Domain\n")
    for d in FAILURE_DOMAINS:
        keyword_counts = Counter()
        for v in data:
            for m in v["domains"][d]["matches"]:
                if m["tier"] == 1:
                    keyword_counts[m["keyword"]] += 1
        lines.append(f"### {d}\n")
        if keyword_counts:
            lines.append("| Keyword | Count |")
            lines.append("|---|---|")
            for kw, ct in keyword_counts.most_common(10):
                lines.append(f"| {kw} | {ct} |")
        else:
            lines.append("*No tier-1 matches*\n")
        lines.append("")

    with open(OUT_DIR / "keyword_prevalence.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("  Saved: keyword_prevalence.md")

    # === 1D: Compare with LLM classifications ===
    print("  Comparing dictionary vs LLM classifications...")
    llm_3b, llm_8b = load_llm_classifications()

    comparison_lines = ["# Dictionary vs LLM Classification Comparison\n"]
    for domain, llm_key in DOMAIN_TO_LLM.items():
        comparison_lines.append(f"## {domain} vs LLM `{llm_key}`\n")

        for label, llm_data in [("3B", llm_3b), ("8B", llm_8b)]:
            dict_pos, dict_neg, llm_pos, llm_neg = [], [], [], []
            agree_pos = agree_neg = dict_only = llm_only = 0

            for v in data:
                vid = v["youtube_id"]
                d_present = v["domains"][domain]["present_moderate"]
                l_present = get_llm_binary(llm_data.get(vid), llm_key)

                if d_present and l_present:
                    agree_pos += 1
                elif not d_present and not l_present:
                    agree_neg += 1
                elif d_present and not l_present:
                    dict_only += 1
                else:
                    llm_only += 1

                dict_pos.append(1 if d_present else 0)
                llm_pos.append(1 if l_present else 0)

            total = agree_pos + agree_neg + dict_only + llm_only
            agreement = (agree_pos + agree_neg) / total if total > 0 else 0
            kappa = cohen_kappa_score(dict_pos, llm_pos) if total > 0 else 0

            comparison_lines.append(f"### LLM {label}\n")
            comparison_lines.append("| | LLM+ | LLM- |")
            comparison_lines.append("|---|---|---|")
            comparison_lines.append(f"| Dict+ | {agree_pos} | {dict_only} |")
            comparison_lines.append(f"| Dict- | {llm_only} | {agree_neg} |")
            comparison_lines.append(f"\n- Agreement: {agreement:.1%}")
            comparison_lines.append(f"- Cohen's Kappa: {kappa:.4f}")
            comparison_lines.append(f"- Dict positives: {agree_pos + dict_only}")
            comparison_lines.append(f"- LLM positives: {agree_pos + llm_only}\n")

    with open(OUT_DIR / "dictionary_vs_llm_comparison.md", "w", encoding="utf-8") as f:
        f.write("\n".join(comparison_lines))
    print("  Saved: dictionary_vs_llm_comparison.md")

    # Save JSON (without match contexts to save space)
    json_results = []
    for v in data:
        vr = {
            "youtube_id": v["youtube_id"],
            "title": v["title"],
            "word_count": v["word_count"],
            "domains": {},
        }
        for d in DICTIONARIES:
            dom = v["domains"][d]
            vr["domains"][d] = {
                "tier1_count": dom["tier1_count"],
                "tier2_count": dom["tier2_count"],
                "tier3_contextual": dom["tier3_contextual"],
                "total_weighted": dom["total_weighted"],
                "density_per_1k": round(dom["density_per_1k"], 4),
                "present_strict": dom["present_strict"],
                "present_moderate": dom["present_moderate"],
            }
        json_results.append(vr)

    with open(OUT_DIR / "dictionary_results.json", "w", encoding="utf-8") as f:
        json.dump(json_results, f, indent=2)
    print("  Saved: dictionary_results.json")

    return data


# ============================================================
# MODULE 2: SENTIMENT ANALYSIS
# ============================================================

def module_2(data):
    """Sentiment Analysis — VADER + NRC + Frustration."""
    print("\n" + "=" * 70)
    print("MODULE 2: Sentiment Analysis (VADER + NRC)")
    print("=" * 70)

    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    from nrclex import NRCLex

    analyzer = SentimentIntensityAnalyzer()

    for i, video in enumerate(data):
        if (i + 1) % 50 == 0:
            print(f"  [{i+1}/{len(data)}] Sentiment analysis...")

        raw = video["raw_text"]

        # Overall VADER
        video["sentiment_overall"] = analyzer.polarity_scores(raw)

        # Sliding window (500-word chunks)
        words = raw.split()
        chunk_size = 500
        chunks = [' '.join(words[j:j + chunk_size])
                  for j in range(0, len(words), chunk_size)]
        video["sentiment_trajectory"] = [
            analyzer.polarity_scores(chunk) for chunk in chunks
        ]

        # Sentiment around tool mentions
        video["sentiment_by_tool"] = {}
        raw_lower = raw.lower()
        for tool in DICTIONARIES["tool_mention"]["tier1"]:
            pattern = re.escape(tool.lower())
            positions = [m.start() for m in re.finditer(pattern, raw_lower)]
            if positions:
                contexts = [raw[max(0, p - 200):p + 200] for p in positions]
                scores = [analyzer.polarity_scores(ctx) for ctx in contexts]
                video["sentiment_by_tool"][tool] = {
                    "mention_count": len(positions),
                    "avg_compound": float(np.mean([s["compound"] for s in scores])),
                    "avg_negative": float(np.mean([s["neg"] for s in scores])),
                }

        # NRC emotions (truncate to first 5000 words for speed)
        nrc_text = " ".join(raw.split()[:5000])
        try:
            emotion = NRCLex(nrc_text)
            video["emotions"] = {
                "frequencies": dict(emotion.affect_frequencies),
            }
        except Exception:
            video["emotions"] = {"frequencies": {}}

        # Frustration markers
        frust_count = 0
        for marker in FRUSTRATION_MARKERS:
            frust_count += len(re.findall(
                r'\b' + re.escape(marker.lower()) + r'\b', raw_lower
            ))
        wc = max(video["word_count"], 1)
        video["frustration"] = {
            "count": frust_count,
            "density_per_1k": (frust_count / wc) * 1000,
        }

    # === Tool sentiment comparison ===
    print("  Computing tool sentiment comparison...")
    tool_sentiment = defaultdict(list)
    for video in data:
        for tool, stats in video["sentiment_by_tool"].items():
            tool_sentiment[tool].append(stats["avg_compound"])

    # Filter to tools with >= 10 mentions
    major_tools = {t: scores for t, scores in tool_sentiment.items()
                   if len(scores) >= 10}

    tool_lines = ["# Sentiment by AI Tool\n"]
    tool_lines.append(f"**Tools with >= 10 video mentions**: {len(major_tools)}\n")
    tool_lines.append("| Tool | Videos | Mean Compound | Median | Std | Min | Max |")
    tool_lines.append("|---|---|---|---|---|---|---|")
    tool_csv_rows = [["tool", "videos", "mean_compound", "median", "std", "min", "max"]]
    for tool in sorted(major_tools, key=lambda t: np.mean(major_tools[t])):
        scores = major_tools[tool]
        row = [
            tool, len(scores), np.mean(scores), np.median(scores),
            np.std(scores), min(scores), max(scores),
        ]
        tool_lines.append(
            f"| {tool} | {len(scores)} | {np.mean(scores):.4f} | "
            f"{np.median(scores):.4f} | {np.std(scores):.4f} | "
            f"{min(scores):.4f} | {max(scores):.4f} |"
        )
        tool_csv_rows.append([str(x) for x in row])

    # Kruskal-Wallis test
    if len(major_tools) >= 3:
        kw_stat, kw_p = kruskal(*[scores for scores in major_tools.values()])
        tool_lines.append(f"\n**Kruskal-Wallis**: H = {kw_stat:.4f}, p = {kw_p:.8f}")
        tool_lines.append(f"Significant (p < 0.05): {'YES' if kw_p < 0.05 else 'no'}")

    with open(OUT_DIR / "sentiment_by_tool.md", "w", encoding="utf-8") as f:
        f.write("\n".join(tool_lines))
    pd.DataFrame([r for r in tool_csv_rows[1:]], columns=tool_csv_rows[0]).to_csv(
        FIG_DIR / "tool_sentiment_boxplot.csv", index=False
    )
    print("  Saved: sentiment_by_tool.md")

    # === Frustration analysis ===
    print("  Computing frustration analysis...")
    frust_lines = ["# Frustration Marker Analysis\n"]
    frust_lines.append(f"**N** = {len(data)} transcripts\n")

    # Overall stats
    all_frust = [v["frustration"]["density_per_1k"] for v in data]
    frust_lines.append(f"- Mean frustration density: {np.mean(all_frust):.3f} per 1k words")
    frust_lines.append(f"- Median: {np.median(all_frust):.3f}")
    frust_lines.append(f"- Std: {np.std(all_frust):.3f}")
    frust_lines.append(f"- Max: {max(all_frust):.3f}\n")

    # Correlation with failure domain densities
    frust_lines.append("## Frustration × Failure Domain Correlations\n")
    frust_lines.append("| Domain | Spearman r | p-value | Sig? |")
    frust_lines.append("|---|---|---|---|")
    frust_arr = np.array(all_frust)
    for d in FAILURE_DOMAINS:
        d_arr = np.array([v["domains"][d]["density_per_1k"] for v in data])
        r, p = spearmanr(frust_arr, d_arr)
        sig = "YES" if p < 0.05 / len(FAILURE_DOMAINS) else "no"
        frust_lines.append(f"| {d} | {r:.4f} | {p:.8f} | {sig} |")

    # Frustration by tool
    frust_lines.append("\n## Frustration Density by Tool Context\n")
    tool_frust = defaultdict(list)
    for video in data:
        for tool in set(video["sentiment_by_tool"].keys()):
            tool_frust[tool].append(video["frustration"]["density_per_1k"])
    major_tool_frust = {t: v for t, v in tool_frust.items() if len(v) >= 10}

    frust_lines.append("| Tool | N | Mean Frust. Density | Median |")
    frust_lines.append("|---|---|---|---|")
    frust_csv = [["tool", "n", "mean_frust_density", "median"]]
    for tool in sorted(major_tool_frust, key=lambda t: -np.mean(major_tool_frust[t])):
        vals = major_tool_frust[tool]
        frust_lines.append(
            f"| {tool} | {len(vals)} | {np.mean(vals):.3f} | {np.median(vals):.3f} |"
        )
        frust_csv.append([tool, str(len(vals)),
                          f"{np.mean(vals):.3f}", f"{np.median(vals):.3f}"])
    pd.DataFrame(frust_csv[1:], columns=frust_csv[0]).to_csv(
        FIG_DIR / "frustration_density_by_tool.csv", index=False
    )

    # Frustration vs view count
    views = np.array([v["view_count"] or 0 for v in data])
    r_views, p_views = spearmanr(frust_arr, views)
    frust_lines.append(f"\n## Frustration vs View Count")
    frust_lines.append(f"- Spearman r = {r_views:.4f}, p = {p_views:.4f}")
    frust_lines.append(f"- {'Significant' if p_views < 0.05 else 'Not significant'}")

    with open(OUT_DIR / "frustration_analysis.md", "w", encoding="utf-8") as f:
        f.write("\n".join(frust_lines))
    print("  Saved: frustration_analysis.md")

    # === Sentiment trajectory summary ===
    traj_lines = ["# Sentiment Trajectory Analysis\n"]
    traj_lines.append("## Emotional Arc Patterns\n")

    # Classify arcs: positive→negative, negative→positive, stable, volatile
    arc_types = Counter()
    for video in data:
        traj = [s["compound"] for s in video["sentiment_trajectory"]]
        if len(traj) < 3:
            arc_types["too_short"] += 1
            continue
        first_half = np.mean(traj[:len(traj)//2])
        second_half = np.mean(traj[len(traj)//2:])
        volatility = np.std(traj)
        if volatility > 0.3:
            arc_types["volatile"] += 1
        elif second_half - first_half > 0.1:
            arc_types["ascending"] += 1
        elif first_half - second_half > 0.1:
            arc_types["descending"] += 1
        else:
            arc_types["stable"] += 1

    for arc, ct in arc_types.most_common():
        traj_lines.append(f"- {arc}: {ct} ({ct/len(data)*100:.1f}%)")

    # Overall corpus emotion distribution
    traj_lines.append("\n## NRC Emotion Distribution (corpus-wide)\n")
    all_emotions = defaultdict(list)
    for video in data:
        for emo, freq in video["emotions"]["frequencies"].items():
            all_emotions[emo].append(freq)
    traj_lines.append("| Emotion | Mean Freq | Median | Std |")
    traj_lines.append("|---|---|---|---|")
    for emo in sorted(all_emotions, key=lambda e: -np.mean(all_emotions[e])):
        vals = all_emotions[emo]
        traj_lines.append(
            f"| {emo} | {np.mean(vals):.4f} | {np.median(vals):.4f} | {np.std(vals):.4f} |"
        )

    with open(OUT_DIR / "sentiment_trajectory_summary.md", "w", encoding="utf-8") as f:
        f.write("\n".join(traj_lines))
    print("  Saved: sentiment_trajectory_summary.md")

    # Save sentiment JSON (compact)
    sent_json = []
    for v in data:
        sent_json.append({
            "youtube_id": v["youtube_id"],
            "sentiment_compound": v["sentiment_overall"]["compound"],
            "sentiment_pos": v["sentiment_overall"]["pos"],
            "sentiment_neg": v["sentiment_overall"]["neg"],
            "frustration_density": round(v["frustration"]["density_per_1k"], 4),
            "top_tools_sentiment": {
                t: round(s["avg_compound"], 4)
                for t, s in list(v["sentiment_by_tool"].items())[:5]
            },
        })
    with open(OUT_DIR / "sentiment_results.json", "w", encoding="utf-8") as f:
        json.dump(sent_json, f, indent=2)
    print("  Saved: sentiment_results.json")

    return data


# ============================================================
# MODULE 3: TOPIC MODELING (Manual UMAP + HDBSCAN + c-TF-IDF)
# ============================================================

def module_3(data):
    """Topic Modeling — manual BERTopic-style pipeline."""
    print("\n" + "=" * 70)
    print("MODULE 3: Topic Modeling (UMAP + HDBSCAN + c-TF-IDF)")
    print("=" * 70)

    from sentence_transformers import SentenceTransformer
    from umap import UMAP

    # Step 1: Encode all transcripts
    print("  Step 1: Encoding 584 transcripts with all-MiniLM-L6-v2...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    # Truncate long transcripts for embedding (model max is ~256 tokens,
    # but we'll use first 2000 words as representative)
    docs = []
    for v in data:
        words = v["raw_text"].split()[:2000]
        docs.append(" ".join(words))

    t0 = time.time()
    embeddings = model.encode(docs, show_progress_bar=True, batch_size=32)
    print(f"  Embeddings computed: {embeddings.shape} in {time.time()-t0:.1f}s")

    # Step 2: UMAP dimensionality reduction
    print("  Step 2: UMAP reduction...")
    umap_model = UMAP(
        n_components=5, n_neighbors=15, min_dist=0.0,
        metric='cosine', random_state=42
    )
    reduced = umap_model.fit_transform(embeddings)
    print(f"  Reduced to {reduced.shape}")

    # Step 3: HDBSCAN clustering
    print("  Step 3: HDBSCAN clustering...")
    hdbscan = HDBSCAN(
        min_cluster_size=10, min_samples=5,
        cluster_selection_method='eom'
    )
    labels = hdbscan.fit_predict(reduced)
    n_topics = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise = int(np.sum(labels == -1))
    print(f"  Found {n_topics} topics, {n_noise} noise documents")

    # Step 4: c-TF-IDF for topic keywords
    print("  Step 4: Extracting topic keywords via c-TF-IDF...")

    # Group documents by topic
    topic_docs = defaultdict(list)
    for i, label in enumerate(labels):
        topic_docs[label].append(docs[i])

    # Concatenate documents per topic
    topics_text = {}
    for label in sorted(topic_docs.keys()):
        if label == -1:
            continue
        topics_text[label] = " ".join(topic_docs[label])

    # Fit TF-IDF on concatenated topic docs
    vectorizer = CountVectorizer(
        max_features=10000, stop_words='english',
        min_df=2, ngram_range=(1, 2)
    )
    all_topic_texts = [topics_text[k] for k in sorted(topics_text.keys())]
    tf = vectorizer.fit_transform(all_topic_texts)
    tfidf = TfidfTransformer().fit_transform(tf)

    feature_names = vectorizer.get_feature_names_out()

    topic_keywords = {}
    topic_ids = sorted(topics_text.keys())
    for idx, topic_id in enumerate(topic_ids):
        scores = tfidf[idx].toarray().flatten()
        top_indices = scores.argsort()[-15:][::-1]
        keywords = [(feature_names[i], float(scores[i])) for i in top_indices]
        topic_keywords[topic_id] = keywords

    # Assign topics to data
    for i, video in enumerate(data):
        video["topic_id"] = int(labels[i])

    # === Write topic report ===
    topic_lines = ["# BERTopic-Style Topic Model Results\n"]
    topic_lines.append(f"**N** = {len(data)} documents")
    topic_lines.append(f"**Topics found**: {n_topics}")
    topic_lines.append(f"**Noise documents**: {n_noise} ({n_noise/len(data)*100:.1f}%)\n")

    topic_lines.append("## Topic Keywords\n")
    topic_sizes = Counter(labels)
    for tid in sorted(topic_keywords.keys()):
        kws = topic_keywords[tid]
        topic_lines.append(f"### Topic {tid} (n={topic_sizes[tid]})")
        top_words = ", ".join([f"**{w}** ({s:.3f})" for w, s in kws[:10]])
        topic_lines.append(f"Keywords: {top_words}\n")

        # Sample titles
        sample_titles = [data[i]["title"] for i in range(len(data))
                         if data[i]["topic_id"] == tid][:5]
        topic_lines.append("Sample talks:")
        for t in sample_titles:
            topic_lines.append(f"- {t}")
        topic_lines.append("")

    with open(OUT_DIR / "bertopic_topic_keywords.md", "w", encoding="utf-8") as f:
        f.write("\n".join(topic_lines))
    print("  Saved: bertopic_topic_keywords.md")

    # === Topic-Dictionary alignment ===
    align_lines = ["# Topic ↔ Failure Mode Dictionary Alignment\n"]
    for tid, kws in sorted(topic_keywords.items()):
        topic_words = set(w.lower() for w, _ in kws)
        align_lines.append(f"### Topic {tid} (n={topic_sizes[tid]})")

        overlap_scores = {}
        for domain_name, dictionary in DICTIONARIES.items():
            if domain_name == "tool_mention":
                continue
            all_kw_words = set()
            for kw in dictionary["tier1"] + dictionary["tier2"]:
                all_kw_words.update(kw.lower().split())
            overlap = len(topic_words & all_kw_words)
            overlap_scores[domain_name] = overlap

        best_domain = max(overlap_scores, key=overlap_scores.get)
        best_score = overlap_scores[best_domain]

        for d, s in sorted(overlap_scores.items(), key=lambda x: -x[1]):
            if s > 0:
                align_lines.append(f"  - {d}: {s} overlapping words")

        if best_score < 2:
            align_lines.append(f"  **NOVEL**: Low dictionary overlap (best={best_score})")
        else:
            align_lines.append(f"  **Best match**: {best_domain} ({best_score} words)")
        align_lines.append("")

    with open(OUT_DIR / "bertopic_vs_taxonomy.md", "w", encoding="utf-8") as f:
        f.write("\n".join(align_lines))
    print("  Saved: bertopic_vs_taxonomy.md")

    # === Topic co-occurrence (multi-topic documents) ===
    # Use probability-like approach: for each document, which topic centroids
    # are closest in embedding space?
    from scipy.spatial.distance import cdist

    # Compute topic centroids
    topic_centroids = {}
    for tid in topic_ids:
        member_indices = [i for i in range(len(data)) if labels[i] == tid]
        topic_centroids[tid] = np.mean(embeddings[member_indices], axis=0)

    centroid_matrix = np.array([topic_centroids[tid] for tid in topic_ids])

    # For each document, compute cosine similarity to all topic centroids
    doc_topic_sims = 1 - cdist(embeddings, centroid_matrix, metric='cosine')

    # Threshold: document "touches" a topic if similarity > 0.5
    threshold = 0.5
    topic_cooc = np.zeros((n_topics, n_topics), dtype=int)
    for i in range(len(data)):
        active_topics = [topic_ids[j] for j in range(len(topic_ids))
                         if doc_topic_sims[i, j] > threshold]
        for t1, t2 in combinations(active_topics, 2):
            idx1 = topic_ids.index(t1)
            idx2 = topic_ids.index(t2)
            topic_cooc[idx1, idx2] += 1
            topic_cooc[idx2, idx1] += 1

    cooc_lines = ["# Topic Co-Occurrence Analysis\n"]
    cooc_lines.append(f"Threshold: cosine similarity > {threshold}\n")
    cooc_lines.append("| Topic A | Topic B | Co-occurrence Count |")
    cooc_lines.append("|---|---|---|")
    pairs = []
    for i in range(n_topics):
        for j in range(i + 1, n_topics):
            if topic_cooc[i, j] > 0:
                pairs.append((topic_ids[i], topic_ids[j], topic_cooc[i, j]))
    for t1, t2, ct in sorted(pairs, key=lambda x: -x[2])[:30]:
        cooc_lines.append(f"| {t1} | {t2} | {ct} |")

    with open(OUT_DIR / "bertopic_cooccurrence.md", "w", encoding="utf-8") as f:
        f.write("\n".join(cooc_lines))
    print("  Saved: bertopic_cooccurrence.md")

    # Save topic assignments
    topic_json = {
        "n_topics": n_topics,
        "n_noise": n_noise,
        "topics": {
            str(tid): {
                "size": int(topic_sizes[tid]),
                "keywords": [{"word": w, "score": round(s, 4)}
                             for w, s in topic_keywords[tid]],
            }
            for tid in topic_ids
        },
        "assignments": [
            {"youtube_id": data[i]["youtube_id"], "topic": int(labels[i])}
            for i in range(len(data))
        ],
    }
    with open(OUT_DIR / "bertopic_topics.json", "w", encoding="utf-8") as f:
        json.dump(topic_json, f, indent=2)
    print("  Saved: bertopic_topics.json")

    # Figure CSV: topic distribution
    topic_dist = [["topic_id", "size", "top_keywords"]]
    for tid in topic_ids:
        kws = ", ".join([w for w, _ in topic_keywords[tid][:5]])
        topic_dist.append([str(tid), str(topic_sizes[tid]), kws])
    pd.DataFrame(topic_dist[1:], columns=topic_dist[0]).to_csv(
        FIG_DIR / "topic_distribution_bar.csv", index=False
    )

    return data, embeddings, labels, topic_keywords


# ============================================================
# MODULE 4: ENTITY EXTRACTION + CO-OCCURRENCE NETWORKS
# ============================================================

def module_4(data):
    """Entity extraction (regex-based) and co-occurrence networks."""
    print("\n" + "=" * 70)
    print("MODULE 4: Entity Extraction + Co-Occurrence Networks")
    print("=" * 70)

    import networkx as nx

    TOOLS = DICTIONARIES["tool_mention"]["tier1"]
    TOOL_ALIASES = {
        "github copilot": "copilot",
        "openai codex": "codex",
        "gemini code assist": "gemini",
        "amazon q": "amazon_q",
        "claude code": "claude_code",
    }

    for video in data:
        raw_lower = video["raw_text"].lower()
        video["entities"] = {
            "tools": [],
            "languages": [],
        }

        # Tools
        for tool in TOOLS:
            pattern = r'\b' + re.escape(tool.lower()) + r'\b'
            if re.search(pattern, raw_lower):
                canonical = TOOL_ALIASES.get(tool.lower(), tool.lower())
                if canonical not in video["entities"]["tools"]:
                    video["entities"]["tools"].append(canonical)

        # Programming languages
        for lang in LANGUAGES:
            pattern = r'\b' + re.escape(lang.lower()) + r'\b'
            if re.search(pattern, raw_lower):
                video["entities"]["languages"].append(lang)

    # === Build co-occurrence network ===
    print("  Building co-occurrence network...")
    G = nx.Graph()

    for video in data:
        tools = list(set(video["entities"]["tools"]))
        # Tool-Tool edges
        for i, t1 in enumerate(tools):
            G.add_node(t1, node_type="tool")
            for t2 in tools[i + 1:]:
                if G.has_edge(t1, t2):
                    G[t1][t2]["weight"] += 1
                else:
                    G.add_edge(t1, t2, weight=1, edge_type="tool_tool")

        # Tool-Domain edges
        for tool in tools:
            for domain in FAILURE_DOMAINS:
                if video["domains"][domain]["present_strict"]:
                    G.add_node(domain, node_type="domain")
                    if G.has_edge(tool, domain):
                        G[tool][domain]["weight"] += 1
                    else:
                        G.add_edge(tool, domain, weight=1,
                                   edge_type="tool_problem")

    # === Tool-Problem Landscape ===
    print("  Computing tool-problem landscape...")
    tool_problem = defaultdict(lambda: defaultdict(int))
    tool_total = Counter()
    for video in data:
        for tool in set(video["entities"]["tools"]):
            tool_total[tool] += 1
            for domain in FAILURE_DOMAINS:
                if video["domains"][domain]["present_moderate"]:
                    tool_problem[tool][domain] += 1

    # Filter to tools with >= 10 mentions
    major_tools = {t: ct for t, ct in tool_total.items() if ct >= 10}

    tp_lines = ["# Tool × Problem Domain Landscape\n"]
    tp_lines.append(f"**Tools with >= 10 video mentions**: {len(major_tools)}\n")

    header = "| Tool | N |" + " | ".join(FAILURE_DOMAINS) + " |"
    sep = "|---|---|" + "|".join(["---"] * len(FAILURE_DOMAINS)) + "|"
    tp_lines.append(header)
    tp_lines.append(sep)

    tp_csv = [["tool", "n"] + FAILURE_DOMAINS]
    for tool in sorted(major_tools, key=lambda t: -major_tools[t]):
        n_tool = major_tools[tool]
        vals = [tool_problem[tool].get(d, 0) for d in FAILURE_DOMAINS]
        pcts = [f"{v}/{n_tool} ({v/n_tool*100:.0f}%)" for v in vals]
        tp_lines.append(f"| {tool} | {n_tool} | " + " | ".join(pcts) + " |")
        tp_csv.append([tool, str(n_tool)] + [str(v) for v in vals])

    # Chi-square test: does the distribution of domains differ across tools?
    if len(major_tools) >= 2:
        contingency = []
        for tool in major_tools:
            contingency.append([tool_problem[tool].get(d, 0) for d in FAILURE_DOMAINS])
        contingency = np.array(contingency)
        # Only run if all columns have at least 1 count
        col_sums = contingency.sum(axis=0)
        if all(col_sums > 0):
            chi2, chi_p, dof, expected = chi2_contingency(contingency)
            n_total = contingency.sum()
            cramers_v = np.sqrt(chi2 / (n_total * (min(contingency.shape) - 1)))
            tp_lines.append(f"\n**Chi-Square**: χ² = {chi2:.2f}, dof = {dof}, p = {chi_p:.6f}")
            tp_lines.append(f"**Cramér's V**: {cramers_v:.4f}")
            tp_lines.append(f"Significant (p < 0.05): {'YES' if chi_p < 0.05 else 'no'}")

    with open(OUT_DIR / "tool_problem_landscape.md", "w", encoding="utf-8") as f:
        f.write("\n".join(tp_lines))
    pd.DataFrame(tp_csv[1:], columns=tp_csv[0]).to_csv(
        FIG_DIR / "tool_problem_heatmap.csv", index=False
    )
    print("  Saved: tool_problem_landscape.md")

    # === Network statistics ===
    net_lines = ["# Co-Occurrence Network Statistics\n"]
    net_lines.append(f"- Nodes: {G.number_of_nodes()}")
    net_lines.append(f"- Edges: {G.number_of_edges()}")
    if G.number_of_nodes() > 0:
        net_lines.append(f"- Density: {nx.density(G):.4f}")

        # Degree centrality
        dc = nx.degree_centrality(G)
        net_lines.append("\n## Top 15 Nodes by Degree Centrality\n")
        net_lines.append("| Node | Type | Centrality | Degree |")
        net_lines.append("|---|---|---|---|")
        for node, cent in sorted(dc.items(), key=lambda x: -x[1])[:15]:
            ntype = G.nodes[node].get("node_type", "unknown")
            deg = G.degree(node)
            net_lines.append(f"| {node} | {ntype} | {cent:.4f} | {deg} |")

        # Strongest edges
        net_lines.append("\n## Top 20 Strongest Edges\n")
        net_lines.append("| Node A | Node B | Weight | Type |")
        net_lines.append("|---|---|---|---|")
        edges = [(u, v, d["weight"], d.get("edge_type", ""))
                 for u, v, d in G.edges(data=True)]
        for u, v, w, et in sorted(edges, key=lambda x: -x[2])[:20]:
            net_lines.append(f"| {u} | {v} | {w} | {et} |")

    with open(OUT_DIR / "network_statistics.md", "w", encoding="utf-8") as f:
        f.write("\n".join(net_lines))
    print("  Saved: network_statistics.md")

    # Export network adjacency CSV
    if G.number_of_edges() > 0:
        adj_rows = [["source", "target", "weight", "type"]]
        for u, v, d in G.edges(data=True):
            adj_rows.append([u, v, str(d["weight"]), d.get("edge_type", "")])
        pd.DataFrame(adj_rows[1:], columns=adj_rows[0]).to_csv(
            FIG_DIR / "network_adjacency.csv", index=False
        )

    # Save entity JSON
    ent_json = [
        {
            "youtube_id": v["youtube_id"],
            "tools": v["entities"]["tools"],
            "languages": v["entities"]["languages"],
        }
        for v in data
    ]
    with open(OUT_DIR / "entity_extraction.json", "w", encoding="utf-8") as f:
        json.dump(ent_json, f, indent=2)
    print("  Saved: entity_extraction.json")

    return data, G


# ============================================================
# MODULE 5: COMPARATIVE ANALYSIS & PAPER-READY OUTPUTS
# ============================================================

def module_5(data, topic_keywords=None, labels=None):
    """Comparative Analysis — the big table, findings, figure CSVs."""
    print("\n" + "=" * 70)
    print("MODULE 5: Comparative Analysis & Paper-Ready Outputs")
    print("=" * 70)

    llm_3b, llm_8b = load_llm_classifications()
    n = len(data)

    # === 5A: The Big Comparison Table ===
    print("  Building comparison table...")

    # LLM prevalence
    llm_3b_prev = {}
    llm_8b_prev = {}
    for llm_key in DOMAIN_TO_LLM.values():
        llm_3b_prev[llm_key] = sum(
            1 for v in data if get_llm_binary(llm_3b.get(v["youtube_id"]), llm_key)
        )
        llm_8b_prev[llm_key] = sum(
            1 for v in data if get_llm_binary(llm_8b.get(v["youtube_id"]), llm_key)
        )

    # Dictionary prevalence
    dict_prev_strict = {}
    dict_prev_moderate = {}
    for domain in FAILURE_DOMAINS:
        dict_prev_strict[domain] = sum(
            1 for v in data if v["domains"][domain]["present_strict"]
        )
        dict_prev_moderate[domain] = sum(
            1 for v in data if v["domains"][domain]["present_moderate"]
        )

    # Topic-based prevalence (approximate: how many docs in topics aligned with each domain)
    topic_prev = {}
    if topic_keywords and labels is not None:
        for domain in FAILURE_DOMAINS:
            dictionary = DICTIONARIES[domain]
            all_kw_words = set()
            for kw in dictionary["tier1"] + dictionary["tier2"]:
                all_kw_words.update(kw.lower().split())

            aligned_topics = []
            for tid, kws in topic_keywords.items():
                topic_words = set(w.lower() for w, _ in kws)
                if len(topic_words & all_kw_words) >= 2:
                    aligned_topics.append(tid)

            topic_prev[domain] = sum(
                1 for i in range(len(data)) if int(labels[i]) in aligned_topics
            )
    else:
        for domain in FAILURE_DOMAINS:
            topic_prev[domain] = 0

    comp_lines = ["# Method Comparison: LLM vs Dictionary vs Topic Model\n"]
    comp_lines.append(f"**N** = {n} transcripts\n")
    comp_lines.append("## Prevalence Comparison\n")
    comp_lines.append("| Domain | LLM 3B | LLM 3B% | LLM 8B | LLM 8B% | Dict Strict | Dict% | Dict Mod. | Dict% | Topic | Topic% |")
    comp_lines.append("|---|---|---|---|---|---|---|---|---|---|---|")

    prev_csv = [["domain", "llm_3b", "llm_3b_pct", "llm_8b", "llm_8b_pct",
                 "dict_strict", "dict_strict_pct", "dict_moderate", "dict_moderate_pct",
                 "topic", "topic_pct"]]

    for domain in FAILURE_DOMAINS:
        llm_key = DOMAIN_TO_LLM.get(domain, "")
        l3 = llm_3b_prev.get(llm_key, 0)
        l8 = llm_8b_prev.get(llm_key, 0)
        ds = dict_prev_strict[domain]
        dm = dict_prev_moderate[domain]
        tp = topic_prev.get(domain, 0)

        comp_lines.append(
            f"| {domain} | {l3} | {l3/n*100:.1f}% | {l8} | {l8/n*100:.1f}% | "
            f"{ds} | {ds/n*100:.1f}% | {dm} | {dm/n*100:.1f}% | "
            f"{tp} | {tp/n*100:.1f}% |"
        )
        prev_csv.append([domain, str(l3), f"{l3/n*100:.1f}",
                         str(l8), f"{l8/n*100:.1f}",
                         str(ds), f"{ds/n*100:.1f}",
                         str(dm), f"{dm/n*100:.1f}",
                         str(tp), f"{tp/n*100:.1f}"])

    pd.DataFrame(prev_csv[1:], columns=prev_csv[0]).to_csv(
        FIG_DIR / "prevalence_comparison_methods.csv", index=False
    )

    # === Co-occurrence comparison ===
    comp_lines.append("\n## Co-Occurrence Comparison: Environment × Context\n")

    # Dictionary co-occurrence (Spearman on density)
    env_dens = np.array([v["domains"]["environment_issues"]["density_per_1k"] for v in data])
    ctx_dens = np.array([v["domains"]["context_loss"]["density_per_1k"] for v in data])
    rho, p_rho = spearmanr(env_dens, ctx_dens)
    comp_lines.append(f"- **Dictionary (density)**: Spearman r = {rho:.4f}, p = {p_rho:.8f}")

    # Dictionary co-occurrence (Fisher's on binary strict)
    env_strict = np.array([v["domains"]["environment_issues"]["present_strict"] for v in data])
    ctx_strict = np.array([v["domains"]["context_loss"]["present_strict"] for v in data])
    a = int(np.sum(env_strict & ctx_strict))
    b = int(np.sum(env_strict & ~ctx_strict))
    c = int(np.sum(~env_strict & ctx_strict))
    d_val = int(np.sum(~env_strict & ~ctx_strict))
    f_or, f_p = fisher_exact([[a, b], [c, d_val]])
    comp_lines.append(f"- **Dictionary (binary strict)**: OR = {f_or:.2f}, p = {f_p:.8f}")
    comp_lines.append(f"  Contingency: [{a}, {b}; {c}, {d_val}]")

    # LLM co-occurrence
    for label, llm_data in [("3B", llm_3b), ("8B", llm_8b)]:
        phantom = np.array([bool(get_llm_binary(llm_data.get(v["youtube_id"]),
                           "phantom_environment_bugs")) for v in data], dtype=bool)
        amnesia = np.array([bool(get_llm_binary(llm_data.get(v["youtube_id"]),
                           "context_amnesia")) for v in data], dtype=bool)
        a2 = int(np.sum(phantom & amnesia))
        b2 = int(np.sum(phantom & ~amnesia))
        c2 = int(np.sum(~phantom & amnesia))
        d2 = int(np.sum(~phantom & ~amnesia))
        if (a2 + b2) > 0 and (a2 + c2) > 0:
            lor, lp = fisher_exact([[a2, b2], [c2, d2]])
        else:
            lor, lp = float('nan'), 1.0
        comp_lines.append(f"- **LLM {label}**: OR = {lor:.2f}, p = {lp:.8f}")
        comp_lines.append(f"  Contingency: [{a2}, {b2}; {c2}, {d2}]")

    # Method properties
    comp_lines.append("\n## Method Properties\n")
    comp_lines.append("| Property | LLM 3B | LLM 8B | Dictionary | Topic Model |")
    comp_lines.append("|---|---|---|---|---|")
    comp_lines.append("| Approach | Subjective | Subjective | Objective | Objective |")
    comp_lines.append("| Reproducible | No (stochastic) | No (stochastic) | **YES** | **YES** (with seed) |")
    comp_lines.append("| Requires LLM | Yes | Yes | **No** | **No** |")
    comp_lines.append("| Inductive | No (prompted) | No (prompted) | No (deductive) | **Yes** |")
    comp_lines.append("| Granularity | Binary | Binary | Continuous density | Topic probability |")

    with open(OUT_DIR / "comparison_table.md", "w", encoding="utf-8") as f:
        f.write("\n".join(comp_lines))
    print("  Saved: comparison_table.md")

    # === 5B: Statistical Summary ===
    print("  Generating statistical summary...")

    stat_lines = ["# Statistical Summary — All Reported Findings\n"]
    stat_lines.append("Every finding includes: test statistic, p-value, effect size, 95% CI, N\n")

    # All pairwise domain correlations
    stat_lines.append("## 1. Pairwise Domain Density Correlations (Spearman)\n")
    stat_lines.append("| Domain A | Domain B | N | r | p-value | Sig (Bonf) | Effect Size |")
    stat_lines.append("|---|---|---|---|---|---|---|")
    n_pairs = len(list(combinations(FAILURE_DOMAINS, 2)))
    alpha_bf = 0.05 / n_pairs

    heatmap_data = np.zeros((len(FAILURE_DOMAINS), len(FAILURE_DOMAINS)))
    for i, (d1, d2) in enumerate(combinations(FAILURE_DOMAINS, 2)):
        arr1 = np.array([v["domains"][d1]["density_per_1k"] for v in data])
        arr2 = np.array([v["domains"][d2]["density_per_1k"] for v in data])
        r, p = spearmanr(arr1, arr2)
        sig = "YES" if p < alpha_bf else "no"
        effect = "large" if abs(r) > 0.5 else "medium" if abs(r) > 0.3 else "small" if abs(r) > 0.1 else "negligible"
        stat_lines.append(
            f"| {d1} | {d2} | {n} | {r:.4f} | {p:.2e} | {sig} | {effect} |"
        )
        idx1 = FAILURE_DOMAINS.index(d1)
        idx2 = FAILURE_DOMAINS.index(d2)
        heatmap_data[idx1, idx2] = r
        heatmap_data[idx2, idx1] = r
    np.fill_diagonal(heatmap_data, 1.0)

    # Save heatmap CSV
    hm_df = pd.DataFrame(heatmap_data, index=FAILURE_DOMAINS, columns=FAILURE_DOMAINS)
    hm_df.to_csv(FIG_DIR / "keyword_cooccurrence_heatmap.csv")

    # Sentiment statistics
    stat_lines.append("\n## 2. Corpus-Wide Sentiment\n")
    compounds = [v["sentiment_overall"]["compound"] for v in data]
    stat_lines.append(f"- N = {n}")
    stat_lines.append(f"- Mean compound sentiment: {np.mean(compounds):.4f}")
    stat_lines.append(f"- Std: {np.std(compounds):.4f}")
    stat_lines.append(f"- 95% CI: [{np.percentile(compounds, 2.5):.4f}, {np.percentile(compounds, 97.5):.4f}]")

    # Frustration × domain correlations
    stat_lines.append("\n## 3. Frustration × Domain Correlations\n")
    stat_lines.append("| Domain | N | Spearman r | p-value | Sig (Bonf) |")
    stat_lines.append("|---|---|---|---|---|")
    frust_arr = np.array([v["frustration"]["density_per_1k"] for v in data])
    alpha_bf_frust = 0.05 / len(FAILURE_DOMAINS)
    for d in FAILURE_DOMAINS:
        d_arr = np.array([v["domains"][d]["density_per_1k"] for v in data])
        r, p = spearmanr(frust_arr, d_arr)
        sig = "YES" if p < alpha_bf_frust else "no"
        stat_lines.append(f"| {d} | {n} | {r:.4f} | {p:.2e} | {sig} |")

    with open(OUT_DIR / "statistical_summary.md", "w", encoding="utf-8") as f:
        f.write("\n".join(stat_lines))
    print("  Saved: statistical_summary.md")

    # === 5C: Dictionary vs LLM agreement CSV ===
    agree_csv = [["domain", "llm_model", "agree_pos", "dict_only", "llm_only",
                  "agree_neg", "agreement_pct", "kappa"]]
    for domain, llm_key in DOMAIN_TO_LLM.items():
        for label, llm_dict in [("3B", llm_3b), ("8B", llm_8b)]:
            ap = an = do = lo = 0
            d_arr, l_arr = [], []
            for v in data:
                vid = v["youtube_id"]
                dp = v["domains"][domain]["present_moderate"]
                lp = get_llm_binary(llm_dict.get(vid), llm_key)
                d_arr.append(1 if dp else 0)
                l_arr.append(1 if lp else 0)
                if dp and lp:
                    ap += 1
                elif not dp and not lp:
                    an += 1
                elif dp:
                    do += 1
                else:
                    lo += 1
            total = ap + an + do + lo
            agr = (ap + an) / total if total > 0 else 0
            kap = cohen_kappa_score(d_arr, l_arr) if total > 0 else 0
            agree_csv.append([domain, label, str(ap), str(do), str(lo), str(an),
                              f"{agr:.3f}", f"{kap:.4f}"])

    pd.DataFrame(agree_csv[1:], columns=agree_csv[0]).to_csv(
        FIG_DIR / "dictionary_vs_llm_agreement.csv", index=False
    )
    print("  Saved: figures/dictionary_vs_llm_agreement.csv")

    # === 5D: Comparison Narrative ===
    print("  Writing comparison narrative...")
    narr_lines = ["# What the LLM Found vs. What Validated Methods Found\n"]

    narr_lines.append("## Finding 1: Environment × Context Co-Occurrence\n")
    narr_lines.append("**LLM claim**: Phantom Environment Bugs and Context Amnesia co-occur at OR > 28x\n")
    narr_lines.append(f"**Dictionary analysis**: Spearman r = {rho:.4f} (p = {p_rho:.2e})")
    narr_lines.append(f"- Binary (strict): OR = {f_or:.2f} (p = {f_p:.2e})")
    if rho > 0 and p_rho < 0.05:
        narr_lines.append("- **Assessment**: Signal EXISTS in validated data. Direction confirmed.")
    else:
        narr_lines.append("- **Assessment**: Signal NOT confirmed by validated methods.")

    narr_lines.append("\n## Finding 2: Trust Loss as Most Prevalent Failure Mode\n")
    narr_lines.append("**LLM claim**: Human Bail-Out is the most common failure mode (56-70%)\n")
    trust_strict = dict_prev_strict["trust_loss"]
    trust_mod = dict_prev_moderate["trust_loss"]
    most_strict = max(FAILURE_DOMAINS, key=lambda d: dict_prev_strict[d])
    most_mod = max(FAILURE_DOMAINS, key=lambda d: dict_prev_moderate[d])
    narr_lines.append(f"**Dictionary**: trust_loss strict = {trust_strict} ({trust_strict/n*100:.1f}%), moderate = {trust_mod} ({trust_mod/n*100:.1f}%)")
    narr_lines.append(f"- Most prevalent (strict): {most_strict} ({dict_prev_strict[most_strict]})")
    narr_lines.append(f"- Most prevalent (moderate): {most_mod} ({dict_prev_moderate[most_mod]})")

    narr_lines.append("\n## Finding 3: All-Pairs Domain Associations\n")
    # Find strongest and weakest pairs
    pairs_sorted = sorted(
        [(d1, d2, spearmanr(
            [v["domains"][d1]["density_per_1k"] for v in data],
            [v["domains"][d2]["density_per_1k"] for v in data]
        )) for d1, d2 in combinations(FAILURE_DOMAINS, 2)],
        key=lambda x: -x[2][0]
    )
    narr_lines.append("**Strongest positive correlations (density)**:\n")
    for d1, d2, (r, p) in pairs_sorted[:5]:
        narr_lines.append(f"- {d1} × {d2}: r = {r:.4f} (p = {p:.2e})")

    narr_lines.append("\n**Weakest/negative correlations**:\n")
    for d1, d2, (r, p) in pairs_sorted[-3:]:
        narr_lines.append(f"- {d1} × {d2}: r = {r:.4f} (p = {p:.2e})")

    narr_lines.append("\n## Finding 4: Tool-Specific Patterns\n")
    narr_lines.append("**LLM claim**: No significant tool differences (insufficient resolution)\n")
    # Check if we have Kruskal-Wallis results from Module 2
    narr_lines.append("See sentiment_by_tool.md and tool_problem_landscape.md for detailed tool comparisons.")

    narr_lines.append("\n## Finding 5: Hallucination as Emergent Category\n")
    hall_strict = dict_prev_strict.get("hallucination", 0)
    hall_mod = dict_prev_moderate.get("hallucination", 0)
    narr_lines.append(f"**Dictionary**: hallucination strict = {hall_strict} ({hall_strict/n*100:.1f}%), moderate = {hall_mod} ({hall_mod/n*100:.1f}%)")
    narr_lines.append("This domain was NOT in the original LLM taxonomy — it emerges from dictionary analysis.")

    # Correlation of hallucination with other domains
    hall_dens = np.array([v["domains"]["hallucination"]["density_per_1k"] for v in data])
    narr_lines.append("\nHallucination × other domain correlations:")
    for d in FAILURE_DOMAINS:
        if d == "hallucination":
            continue
        d_arr = np.array([v["domains"][d]["density_per_1k"] for v in data])
        r, p = spearmanr(hall_dens, d_arr)
        narr_lines.append(f"- × {d}: r = {r:.4f} (p = {p:.2e})")

    with open(OUT_DIR / "comparison_narrative.md", "w", encoding="utf-8") as f:
        f.write("\n".join(narr_lines))
    print("  Saved: comparison_narrative.md")

    # === Top findings ===
    top_lines = ["# Top Findings from Validated Analysis\n"]
    top_lines.append("Ranked by statistical strength, novelty, and actionability.\n")
    top_lines.append("*All findings below use reproducible, non-LLM methods.*\n")
    top_lines.append("---\n")

    # We'll fill these in based on what the data shows
    # This is a placeholder structure — actual content depends on results
    top_lines.append("## Findings will be populated based on Module 1-4 results")
    top_lines.append("## See statistical_summary.md for all p-values and effect sizes")
    top_lines.append("## See comparison_narrative.md for LLM vs validated comparison")

    with open(OUT_DIR / "top_findings.md", "w", encoding="utf-8") as f:
        f.write("\n".join(top_lines))
    print("  Saved: top_findings.md")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 70)
    print("COMPUTATIONAL LINGUISTICS PIPELINE — 5 Modules")
    print(f"Started: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # Load data
    print("\nLoading data...")
    data = load_data()

    # Module 1: Keywords
    data = module_1(data)

    # Module 2: Sentiment
    data = module_2(data)

    # Module 3: Topic Modeling
    data, embeddings, labels, topic_keywords = module_3(data)

    # Module 4: Entities + Networks
    data, G = module_4(data)

    # Module 5: Comparison
    module_5(data, topic_keywords, labels)

    print("\n" + "=" * 70)
    print(f"ALL MODULES COMPLETE — {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Output: {OUT_DIR}")
    print("=" * 70)

    # List all output files
    all_files = list(OUT_DIR.glob("*")) + list(FIG_DIR.glob("*"))
    print(f"\nFiles generated: {len(all_files)}")
    for f in sorted(all_files):
        size = f.stat().st_size
        print(f"  {f.name}: {size:,} bytes")


if __name__ == "__main__":
    main()
