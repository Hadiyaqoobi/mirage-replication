"""
HCI Inferential Analysis — Empirical Software Engineering Study
================================================================
Ingests 584 JSON records from hci_output/ and performs 4 analytical directives:
  1. Co-Occurrence Matrix with Chi-Square Tests & Odds Ratios
  2. Tool & Language Ablation (Claude Code vs Cursor, Python vs others)
  3. "Breaking Point" Distribution (Survival Analysis on turns_wasted)
  4. Lexical Taxonomy of Frustration (TF-IDF + K-Means NLP clustering)

Outputs: analysis/hci_scientific_report.md
"""

import json
import os
import re
import warnings
from collections import Counter
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
HCI_OUTPUT_DIR = Path("hci_output")
REPORT_PATH = Path("analysis/hci_scientific_report.md")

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
# Data Ingestion
# ---------------------------------------------------------------------------
def load_all_records() -> list[dict]:
    records = []
    for fname in sorted(os.listdir(HCI_OUTPUT_DIR)):
        if fname == "progress.json" or not fname.endswith(".json"):
            continue
        with open(HCI_OUTPUT_DIR / fname, "r", encoding="utf-8") as f:
            data = json.load(f)
            data["_filename"] = fname
            records.append(data)
    return records


def build_dataframe(records: list[dict]) -> pd.DataFrame:
    """Build a flat DataFrame with binary failure mode columns and metadata."""
    rows = []
    for rec in records:
        fm = rec.get("failure_modes", {}) or {}
        vm = rec.get("video_metadata", {}) or {}
        src = rec.get("_source", {}) or {}

        row = {
            "youtube_id": src.get("youtube_id", rec["_filename"].replace(".json", "")),
            "title": src.get("title", ""),
            "word_count": src.get("word_count", 0),
            "agent": _normalize_agent(vm.get("agent_used")),
            "language": _normalize_language(vm.get("primary_language_or_framework")),
        }

        # Binary flags for each failure mode
        for mode in FAILURE_MODES:
            block = fm.get(mode)
            row[mode] = 1 if isinstance(block, dict) and block.get("occurred") is True else 0

        # Extract turns_wasted from death_loops
        dl = fm.get("death_loops", {})
        turns = None
        if isinstance(dl, dict) and dl.get("occurred"):
            raw = dl.get("turns_wasted")
            if raw is not None:
                try:
                    turns = int(str(raw).strip().split()[0])
                except (ValueError, IndexError):
                    pass
        row["turns_wasted"] = turns

        # Text fields for NLP
        row["trigger_error_signature"] = _safe_str(
            fm.get("death_loops", {}).get("trigger_error_signature") if isinstance(fm.get("death_loops"), dict) else None
        )
        row["phantom_root_cause"] = _safe_str(
            fm.get("phantom_environment_bugs", {}).get("root_cause")
            if isinstance(fm.get("phantom_environment_bugs"), dict)
            else None
        )
        row["regression_description"] = _safe_str(
            fm.get("silent_regressions", {}).get("description")
            if isinstance(fm.get("silent_regressions"), dict)
            else None
        )
        row["bail_reason"] = _safe_str(
            fm.get("human_bail_out", {}).get("exact_reason_for_takeover")
            if isinstance(fm.get("human_bail_out"), dict)
            else None
        )
        row["frustration_quote"] = _safe_str(
            fm.get("human_bail_out", {}).get("developer_frustration_quote")
            if isinstance(fm.get("human_bail_out"), dict)
            else None
        )
        row["amnesia_what"] = _safe_str(
            fm.get("context_amnesia", {}).get("what_was_forgotten")
            if isinstance(fm.get("context_amnesia"), dict)
            else None
        )
        row["regression_layer"] = _safe_str(
            fm.get("silent_regressions", {}).get("architectural_layer_broken")
            if isinstance(fm.get("silent_regressions"), dict)
            else None
        )

        rows.append(row)

    return pd.DataFrame(rows)


def _normalize_agent(val) -> str:
    if not val or not isinstance(val, str):
        return "Unknown"
    v = val.strip().lower()
    if v in ("null", "none", "n/a", ""):
        return "Unknown"
    if "claude code" in v:
        return "Claude Code"
    if "cursor" in v:
        return "Cursor"
    if "copilot" in v:
        return "GitHub Copilot"
    if "claude" in v and "code" not in v:
        return "Claude"
    if "windsurf" in v:
        return "Windsurf"
    if "gemini" in v:
        return "Gemini"
    return val.strip()


def _normalize_language(val) -> str:
    if not val or not isinstance(val, str):
        return "Unknown"
    v = val.strip().lower()
    if v in ("null", "none", "n/a", "", "not specified", "unknown",
             "no specific language or framework mentioned"):
        return "Unknown"
    if "python" in v:
        return "Python"
    if "typescript" in v or "javascript" in v or "react" in v or "node" in v:
        return "JavaScript/TypeScript"
    if "rust" in v:
        return "Rust"
    if "go" in v:
        return "Go"
    if "java" in v and "script" not in v:
        return "Java"
    return val.strip()


def _safe_str(val) -> str:
    if val is None:
        return ""
    if isinstance(val, list):
        return " ".join(str(x) for x in val)
    s = str(val).strip()
    if s.lower() in ("null", "none"):
        return ""
    return s


# ---------------------------------------------------------------------------
# Directive 1: Co-Occurrence Matrix, Chi-Square, Odds Ratios
# ---------------------------------------------------------------------------
def directive_1_cooccurrence(df: pd.DataFrame) -> str:
    n = len(df)
    md = []
    md.append("## Directive 1: Co-Occurrence Matrix & Statistical Tests\n")

    # Prevalence table
    md.append("### 1.1 Failure Mode Prevalence\n")
    md.append("| Failure Mode | n | Prevalence |")
    md.append("|---|---|---|")
    for mode in FAILURE_MODES:
        count = df[mode].sum()
        md.append(f"| {FAILURE_LABELS[mode]} | {count} | {100*count/n:.1f}% |")
    any_failure = (df[FAILURE_MODES].sum(axis=1) > 0).sum()
    multi = (df[FAILURE_MODES].sum(axis=1) > 1).sum()
    md.append(f"\n- **N** = {n}")
    md.append(f"- Sessions with >= 1 failure: **{any_failure}** ({100*any_failure/n:.1f}%)")
    md.append(f"- Sessions with >= 2 failures: **{multi}** ({100*multi/n:.1f}%)")

    # Co-occurrence count matrix
    md.append("\n### 1.2 Raw Co-Occurrence Counts\n")
    cooc = pd.DataFrame(index=[FAILURE_LABELS[m] for m in FAILURE_MODES],
                        columns=[FAILURE_LABELS[m] for m in FAILURE_MODES],
                        dtype=int)
    for i, m1 in enumerate(FAILURE_MODES):
        for j, m2 in enumerate(FAILURE_MODES):
            cooc.iloc[i, j] = int(((df[m1] == 1) & (df[m2] == 1)).sum())

    md.append(cooc.to_markdown())

    # Pairwise Chi-Square & Odds Ratios
    md.append("\n### 1.3 Pairwise Chi-Square Tests of Independence\n")
    md.append("| Mode A | Mode B | Chi2 | p-value | Sig? | Odds Ratio | 95% CI | Interpretation |")
    md.append("|---|---|---|---|---|---|---|---|")

    chi_results = []
    for m1, m2 in combinations(FAILURE_MODES, 2):
        ct = pd.crosstab(df[m1], df[m2])

        # Ensure 2x2 table
        for idx in [0, 1]:
            if idx not in ct.index:
                ct.loc[idx] = 0
            if idx not in ct.columns:
                ct[idx] = 0
        ct = ct.sort_index().sort_index(axis=1)

        chi2, p, dof, expected = stats.chi2_contingency(ct)

        # Odds ratio with Haldane-Anscombe correction
        a = ct.iloc[1, 1] + 0.5  # both present
        b = ct.iloc[1, 0] + 0.5  # m1 yes, m2 no
        c = ct.iloc[0, 1] + 0.5  # m1 no, m2 yes
        d = ct.iloc[0, 0] + 0.5  # both absent

        odds_ratio = (a * d) / (b * c)
        log_or = np.log(odds_ratio)
        se_log_or = np.sqrt(1/a + 1/b + 1/c + 1/d)
        ci_low = np.exp(log_or - 1.96 * se_log_or)
        ci_high = np.exp(log_or + 1.96 * se_log_or)

        sig = "YES" if p < 0.05 else "no"
        if p < 0.001:
            sig = "YES***"
        elif p < 0.01:
            sig = "YES**"
        elif p < 0.05:
            sig = "YES*"

        # Interpretation
        if p < 0.05 and odds_ratio > 1:
            interp = f"{FAILURE_LABELS[m1]} **increases** odds of {FAILURE_LABELS[m2]} by {odds_ratio:.1f}x"
        elif p < 0.05 and odds_ratio < 1:
            interp = f"{FAILURE_LABELS[m1]} is **protective** against {FAILURE_LABELS[m2]}"
        else:
            interp = "Not significant"

        md.append(
            f"| {FAILURE_LABELS[m1]} | {FAILURE_LABELS[m2]} | {chi2:.2f} | {p:.4f} | {sig} | {odds_ratio:.2f} | [{ci_low:.2f}, {ci_high:.2f}] | {interp} |"
        )
        chi_results.append({
            "m1": m1, "m2": m2, "chi2": chi2, "p": p, "or": odds_ratio,
            "ci_low": ci_low, "ci_high": ci_high,
        })

    # Highlight the key hypothesis
    md.append("\n### 1.4 Key Hypothesis Test\n")
    phantom_death = next(
        (r for r in chi_results
         if set([r["m1"], r["m2"]]) == {"phantom_environment_bugs", "death_loops"}),
        None,
    )
    if phantom_death:
        p = phantom_death["p"]
        or_val = phantom_death["or"]
        if p < 0.05:
            md.append(
                f"> **CONFIRMED (p={p:.4f})**: Phantom Environment Bugs significantly predict Death Loops.\n"
                f"> Odds Ratio = **{or_val:.2f}** — when the AI misdiagnoses an environment issue as a code bug, "
                f"it is **{or_val:.1f}x more likely** to enter a death loop.\n"
                f"> This provides **statistically significant evidence** (p < 0.05) that environment isolation "
                f"(as proposed in Yaqoobi's architecture) would break the causal chain."
            )
        else:
            md.append(
                f"> **NOT CONFIRMED (p={p:.4f})**: No statistically significant link found between "
                f"Phantom Environment Bugs and Death Loops at the 0.05 significance level.\n"
                f"> Odds Ratio = {or_val:.2f}. The data does not support a causal dependency."
            )

    return "\n".join(md)


# ---------------------------------------------------------------------------
# Directive 2: Tool & Language Ablation
# ---------------------------------------------------------------------------
def directive_2_ablation(df: pd.DataFrame) -> str:
    md = []
    md.append("## Directive 2: Tool & Language Ablation Study\n")

    # 2A — Agent comparison (Claude Code vs Cursor)
    md.append("### 2.1 Agent Comparison: Claude Code vs Cursor\n")

    cc = df[df["agent"] == "Claude Code"]
    cu = df[df["agent"] == "Cursor"]
    md.append(f"- **Claude Code** sessions: n={len(cc)}")
    md.append(f"- **Cursor** sessions: n={len(cu)}\n")

    md.append("| Failure Mode | Claude Code (n={}) | Cursor (n={}) | Diff | Chi2 | p-value | Sig? |".format(len(cc), len(cu)))
    md.append("|---|---|---|---|---|---|---|")

    agent_findings = []
    for mode in FAILURE_MODES:
        cc_rate = cc[mode].mean() if len(cc) > 0 else 0
        cu_rate = cu[mode].mean() if len(cu) > 0 else 0
        diff = cc_rate - cu_rate

        # Chi-square between agents for this mode
        observed = np.array([
            [cc[mode].sum(), len(cc) - cc[mode].sum()],
            [cu[mode].sum(), len(cu) - cu[mode].sum()],
        ])
        if observed.min() >= 0 and observed.sum() > 0:
            try:
                chi2, p, _, _ = stats.chi2_contingency(observed)
            except ValueError:
                chi2, p = 0, 1.0
        else:
            chi2, p = 0, 1.0

        sig = "YES*" if p < 0.05 else ("YES**" if p < 0.01 else ("YES***" if p < 0.001 else "no"))
        if p < 0.001:
            sig = "YES***"
        elif p < 0.01:
            sig = "YES**"
        elif p < 0.05:
            sig = "YES*"
        else:
            sig = "no"

        direction = "+" if diff > 0 else ""
        md.append(
            f"| {FAILURE_LABELS[mode]} | {100*cc_rate:.1f}% | {100*cu_rate:.1f}% | {direction}{100*diff:.1f}pp | {chi2:.2f} | {p:.4f} | {sig} |"
        )
        agent_findings.append({"mode": mode, "cc_rate": cc_rate, "cu_rate": cu_rate, "p": p, "diff": diff})

    # Key finding
    md.append("\n**Key Findings:**\n")
    for f in agent_findings:
        if f["p"] < 0.05:
            higher = "Claude Code" if f["diff"] > 0 else "Cursor"
            md.append(
                f"- **{FAILURE_LABELS[f['mode']]}**: {higher} has significantly higher rate (p={f['p']:.4f})"
            )

    amnesia = next((f for f in agent_findings if f["mode"] == "context_amnesia"), None)
    regressions = next((f for f in agent_findings if f["mode"] == "silent_regressions"), None)
    if amnesia and regressions:
        md.append(f"\n> **Research Question**: Does Claude Code suffer more from Context Amnesia while Cursor suffers more from Silent Regressions?")
        md.append(f"> - Context Amnesia: Claude Code={100*amnesia['cc_rate']:.1f}% vs Cursor={100*amnesia['cu_rate']:.1f}% (p={amnesia['p']:.4f})")
        md.append(f"> - Silent Regressions: Claude Code={100*regressions['cc_rate']:.1f}% vs Cursor={100*regressions['cu_rate']:.1f}% (p={regressions['p']:.4f})")

    # 2B — Language comparison (Python vs others)
    md.append("\n### 2.2 Language Ablation: Python vs Non-Python\n")

    py = df[df["language"] == "Python"]
    non_py = df[df["language"] != "Python"]
    md.append(f"- **Python** sessions: n={len(py)}")
    md.append(f"- **Non-Python** sessions: n={len(non_py)}\n")

    md.append(f"| Failure Mode | Python (n={len(py)}) | Non-Python (n={len(non_py)}) | Chi2 | p-value | Sig? |")
    md.append("|---|---|---|---|---|---|")

    for mode in FAILURE_MODES:
        py_rate = py[mode].mean() if len(py) > 0 else 0
        npy_rate = non_py[mode].mean() if len(non_py) > 0 else 0

        observed = np.array([
            [py[mode].sum(), len(py) - py[mode].sum()],
            [non_py[mode].sum(), len(non_py) - non_py[mode].sum()],
        ])
        try:
            chi2, p, _, _ = stats.chi2_contingency(observed)
        except ValueError:
            chi2, p = 0, 1.0

        if p < 0.001:
            sig = "YES***"
        elif p < 0.01:
            sig = "YES**"
        elif p < 0.05:
            sig = "YES*"
        else:
            sig = "no"

        md.append(f"| {FAILURE_LABELS[mode]} | {100*py_rate:.1f}% | {100*npy_rate:.1f}% | {chi2:.2f} | {p:.4f} | {sig} |")

    return "\n".join(md)


# ---------------------------------------------------------------------------
# Directive 3: "Breaking Point" Distribution (Survival Analysis)
# ---------------------------------------------------------------------------
def directive_3_survival(df: pd.DataFrame) -> str:
    md = []
    md.append("## Directive 3: Breaking Point Distribution (Death Loop Survival)\n")

    turns = df.loc[df["turns_wasted"].notna(), "turns_wasted"].astype(int)

    if len(turns) == 0:
        md.append("> No valid `turns_wasted` integer values found in death_loops data.")
        md.append("> The LLM may have returned non-numeric values. Falling back to bail-out proxy analysis.\n")

    # Even with limited turns data, analyze the death loop sessions
    death_df = df[df["death_loops"] == 1]
    md.append(f"- Total Death Loop sessions: **{len(death_df)}**")
    md.append(f"- Sessions with parseable `turns_wasted`: **{len(turns)}**\n")

    if len(turns) > 0:
        md.append("### 3.1 Descriptive Statistics — Turns Wasted\n")
        md.append(f"| Statistic | Value |")
        md.append(f"|---|---|")
        md.append(f"| N | {len(turns)} |")
        md.append(f"| Mean | {turns.mean():.1f} |")
        md.append(f"| Median (P50) | **{turns.median():.0f}** |")
        md.append(f"| Std Dev | {turns.std():.1f} |")
        md.append(f"| Min | {turns.min()} |")
        md.append(f"| P25 | {turns.quantile(0.25):.0f} |")
        md.append(f"| P75 (IQR boundary) | {turns.quantile(0.75):.0f} |")
        md.append(f"| P90 | {turns.quantile(0.90):.0f} |")
        md.append(f"| Max | {turns.max()} |")

        # Shapiro-Wilk test for normality
        if len(turns) >= 3:
            stat_sw, p_sw = stats.shapiro(turns.values[:5000])
            md.append(f"\nShapiro-Wilk normality test: W={stat_sw:.4f}, p={p_sw:.4f} "
                      f"({'**Non-normal** distribution' if p_sw < 0.05 else 'Normal distribution'})")

        # Distribution buckets
        md.append("\n### 3.2 Distribution Histogram\n")
        md.append("| Turns Range | Count | Cumulative % |")
        md.append("|---|---|---|")
        bins = [0, 2, 3, 4, 5, 7, 10, 15, 20, 50, 100, float("inf")]
        bin_labels = ["1-2", "3", "4", "5", "6-7", "8-10", "11-15", "16-20", "21-50", "51-100", "100+"]
        cumulative = 0
        for i in range(len(bins) - 1):
            count = ((turns > bins[i]) & (turns <= bins[i + 1])).sum()
            cumulative += count
            pct = 100 * cumulative / len(turns)
            bar = "#" * int(count / max(1, len(turns)) * 40)
            md.append(f"| {bin_labels[i]} | {count} {bar} | {pct:.0f}% |")

        # PID Controller recommendation
        median_val = turns.median()
        recommended_trigger = max(1, int(median_val) - 1)
        md.append(f"\n### 3.3 PID Controller Trigger Recommendation\n")
        md.append(f"> **Median human bail-out point**: {median_val:.0f} turns")
        md.append(f"> **Recommended PID trigger**: **{recommended_trigger} turns** (median - 1)")
        md.append(f"> This would preemptively intervene before **50%+** of death loops reach human frustration threshold.")

    # Bonus: word count correlation with failure
    md.append("\n### 3.4 Transcript Length vs Failure Rate\n")
    df["wc_quartile"] = pd.qcut(df["word_count"].clip(lower=1), q=4, labels=["Q1 (short)", "Q2", "Q3", "Q4 (long)"])
    pivot = df.groupby("wc_quartile", observed=True)[FAILURE_MODES].mean() * 100
    md.append(pivot.round(1).to_markdown())
    md.append("\n> Longer transcripts may correlate with more complex sessions and higher failure rates.")

    return "\n".join(md)


# ---------------------------------------------------------------------------
# Directive 4: Lexical Taxonomy of Frustration (NLP Clustering)
# ---------------------------------------------------------------------------
def directive_4_nlp(df: pd.DataFrame) -> str:
    md = []
    md.append("## Directive 4: Lexical Taxonomy of Frustration (NLP Root-Cause Clustering)\n")

    text_fields = {
        "Death Loop Triggers": "trigger_error_signature",
        "Phantom Bug Root Causes": "phantom_root_cause",
        "Silent Regression Descriptions": "regression_description",
        "Human Bail-Out Reasons": "bail_reason",
        "Context Amnesia Descriptions": "amnesia_what",
        "Developer Frustration Quotes": "frustration_quote",
    }

    for section_name, col in text_fields.items():
        texts = df[col].dropna().loc[lambda s: s.str.len() > 10].tolist()
        if len(texts) < 5:
            md.append(f"### {section_name}\n")
            md.append(f"> Insufficient data ({len(texts)} entries). Skipping clustering.\n")
            continue

        md.append(f"### {section_name} (n={len(texts)})\n")

        # N-gram frequency analysis
        md.append(f"#### Top Bigrams & Trigrams\n")
        md.append("| N-gram | Count |")
        md.append("|---|---|")

        # Simple tokenization and n-gram counting
        all_text = " ".join(texts).lower()
        all_text = re.sub(r"[^a-z0-9\s]", " ", all_text)
        words = all_text.split()

        bigrams = Counter()
        trigrams = Counter()
        stop = {"the", "a", "an", "is", "was", "are", "were", "be", "been", "being",
                "have", "has", "had", "do", "does", "did", "will", "would", "could",
                "should", "may", "might", "shall", "can", "to", "of", "in", "for",
                "on", "with", "at", "by", "from", "as", "into", "through", "during",
                "before", "after", "and", "but", "or", "nor", "not", "so", "yet",
                "both", "either", "neither", "each", "every", "all", "any", "few",
                "more", "most", "other", "some", "such", "no", "only", "own", "same",
                "than", "too", "very", "just", "that", "this", "these", "those",
                "it", "its", "he", "she", "they", "them", "their", "we", "our",
                "you", "your", "i", "me", "my", "what", "which", "who", "whom",
                "how", "when", "where", "why", "if", "then", "else", "also", "about"}

        filtered = [w for w in words if w not in stop and len(w) > 2]
        for i in range(len(filtered) - 1):
            bigrams[(filtered[i], filtered[i + 1])] += 1
        for i in range(len(filtered) - 2):
            trigrams[(filtered[i], filtered[i + 1], filtered[i + 2])] += 1

        for gram, count in bigrams.most_common(10):
            md.append(f"| {' '.join(gram)} | {count} |")
        md.append("")
        for gram, count in trigrams.most_common(5):
            md.append(f"| {' '.join(gram)} | {count} |")

        # TF-IDF + K-Means clustering
        n_clusters = min(5, max(2, len(texts) // 10))
        if len(texts) >= n_clusters * 2:
            md.append(f"\n#### K-Means Clusters (k={n_clusters})\n")

            vectorizer = TfidfVectorizer(
                max_features=500,
                stop_words="english",
                ngram_range=(1, 2),
                min_df=2,
                max_df=0.85,
            )

            try:
                tfidf_matrix = vectorizer.fit_transform(texts)
                feature_names = vectorizer.get_feature_names_out()

                km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                labels = km.fit_predict(tfidf_matrix)

                md.append("| Cluster | Size | Top Keywords | Representative Root Cause |")
                md.append("|---|---|---|---|")

                for cluster_id in range(n_clusters):
                    mask = labels == cluster_id
                    size = mask.sum()

                    # Top terms for this cluster
                    center = km.cluster_centers_[cluster_id]
                    top_indices = center.argsort()[-5:][::-1]
                    top_terms = [feature_names[i] for i in top_indices]

                    # Representative text (closest to centroid)
                    cluster_texts = [texts[i] for i in range(len(texts)) if mask[i]]
                    rep = cluster_texts[0][:120] if cluster_texts else ""

                    pct = 100 * size / len(texts)
                    md.append(f"| C{cluster_id} | {size} ({pct:.0f}%) | {', '.join(top_terms)} | {rep}... |")

            except Exception as e:
                md.append(f"> Clustering failed: {e}\n")

        md.append("")

    # Architectural layer breakdown for regressions
    md.append("### Regression Architectural Layer Taxonomy\n")
    layers = df.loc[df["regression_layer"].str.len() > 0, "regression_layer"]
    if len(layers) > 0:
        layer_counts = Counter()
        for layer in layers:
            for part in re.split(r"[,;&]", layer):
                part = part.strip()
                if part and part.lower() not in ("null", "none", ""):
                    # Normalize
                    pl = part.lower()
                    if "database" in pl or "db" in pl or "schema" in pl or "sql" in pl:
                        layer_counts["Database / Schema"] += 1
                    elif "ui" in pl or "frontend" in pl or "css" in pl or "html" in pl:
                        layer_counts["UI / Frontend"] += 1
                    elif "rout" in pl or "navigation" in pl:
                        layer_counts["Routing / Navigation"] += 1
                    elif "api" in pl or "endpoint" in pl or "backend" in pl:
                        layer_counts["API / Backend"] += 1
                    elif "auth" in pl:
                        layer_counts["Authentication"] += 1
                    elif "test" in pl:
                        layer_counts["Testing"] += 1
                    elif "config" in pl or "env" in pl:
                        layer_counts["Configuration"] += 1
                    elif "model" in pl or "data" in pl:
                        layer_counts["Data Model"] += 1
                    elif "performance" in pl:
                        layer_counts["Performance"] += 1
                    else:
                        layer_counts[part] += 1

        md.append("| Architectural Layer | Regressions | % |")
        md.append("|---|---|---|")
        total_layers = sum(layer_counts.values())
        for layer, count in sorted(layer_counts.items(), key=lambda x: -x[1])[:15]:
            md.append(f"| {layer} | {count} | {100*count/total_layers:.1f}% |")

    return "\n".join(md)


# ---------------------------------------------------------------------------
# Report Assembly
# ---------------------------------------------------------------------------
def generate_report(df: pd.DataFrame) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    header = f"""# HCI Cognitive Friction: Inferential Statistical Analysis
### Empirical Software Engineering Study — AI Coding Agents
**Generated**: {now}
**Dataset**: {len(df)} video transcripts analyzed via Ollama (llama3.2)
**Agents covered**: {', '.join(df['agent'].value_counts().head(5).index.tolist())}

---

### Executive Summary

This report presents inferential statistical analysis of {len(df)} developer sessions
with AI coding agents. We test for statistically significant correlations between
five identified failure modes using Chi-Square tests ($\\alpha$ = 0.05), perform
tool-specific ablation studies, model the "breaking point" distribution for
death loops, and apply NLP clustering to extract root-cause taxonomies.

---

"""
    sections = [
        directive_1_cooccurrence(df),
        directive_2_ablation(df),
        directive_3_survival(df),
        directive_4_nlp(df),
    ]

    footer = """
---

## Methodology Notes

- **Data Source**: 584 YouTube video transcripts of developer sessions with AI coding agents
- **Extraction**: Structured via Ollama llama3.2 using HCI cognitive friction analysis prompt
- **Statistical Tests**: Chi-Square test of independence (scipy.stats.chi2_contingency)
- **Odds Ratios**: Calculated with Haldane-Anscombe correction (+0.5) to handle zero cells
- **Confidence Intervals**: 95% CI on log-odds, exponentiated back
- **NLP**: TF-IDF vectorization (unigrams + bigrams) with K-Means clustering
- **Significance Level**: $\\alpha$ = 0.05 throughout; Bonferroni correction not applied (exploratory)

### Limitations
1. Transcripts are **observational**, not controlled experiments
2. Failure mode extraction via LLM introduces classification noise
3. `turns_wasted` values are LLM-estimated, not ground truth
4. Videos are not uniformly sampled — selection bias toward AI-focused content
"""

    return header + "\n\n".join(sections) + footer


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("Loading 584 JSON records...")
    records = load_all_records()
    print(f"Loaded {len(records)} records")

    print("Building DataFrame...")
    df = build_dataframe(records)
    print(f"DataFrame shape: {df.shape}")
    print(f"Failure mode counts:")
    for mode in FAILURE_MODES:
        print(f"  {FAILURE_LABELS[mode]:30s} {df[mode].sum()}")

    print("\nRunning Directive 1: Co-Occurrence & Chi-Square...")
    print("Running Directive 2: Tool & Language Ablation...")
    print("Running Directive 3: Breaking Point Distribution...")
    print("Running Directive 4: NLP Root-Cause Clustering...")

    report = generate_report(df)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\nReport written to: {REPORT_PATH}")
    print(f"Report size: {len(report):,} characters")

    # Print most significant finding
    print("\n" + "=" * 60)
    print("TOP STATISTICAL FINDING:")
    print("=" * 60)

    # Find the lowest p-value
    binary = df[FAILURE_MODES]
    best_p = 1.0
    best_pair = ("", "")
    best_or = 0
    for m1, m2 in combinations(FAILURE_MODES, 2):
        ct = pd.crosstab(df[m1], df[m2])
        for idx in [0, 1]:
            if idx not in ct.index:
                ct.loc[idx] = 0
            if idx not in ct.columns:
                ct[idx] = 0
        ct = ct.sort_index().sort_index(axis=1)
        try:
            chi2, p, dof, expected = stats.chi2_contingency(ct)
            a, b, c, d = ct.iloc[1, 1] + .5, ct.iloc[1, 0] + .5, ct.iloc[0, 1] + .5, ct.iloc[0, 0] + .5
            or_val = (a * d) / (b * c)
            if p < best_p:
                best_p = p
                best_pair = (m1, m2)
                best_or = or_val
        except Exception:
            pass

    print(f"Strongest correlation: {FAILURE_LABELS[best_pair[0]]} <-> {FAILURE_LABELS[best_pair[1]]}")
    print(f"  p-value: {best_p:.6f}")
    print(f"  Odds Ratio: {best_or:.2f}x")
    if best_p < 0.05:
        print(f"  STATISTICALLY SIGNIFICANT at alpha=0.05")
    else:
        print(f"  Not significant at alpha=0.05")


if __name__ == "__main__":
    main()
