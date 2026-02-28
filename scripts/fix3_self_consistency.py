#!/usr/bin/env python3
"""
fix3_self_consistency.py
Verify that temperature=0.0 produces deterministic outputs by running
10 passages 3 times through each model.

Addresses Deep Research §7.4: "Stochasticity at temperature=0.0"
"""
import json
import os
import re
import time
import random
import requests
import sys

try:
    from google import genai
    from google.genai.types import GenerateContentConfig
except ImportError:
    print("Installing google-genai...")
    os.system("pip install google-genai")
    from google import genai
    from google.genai.types import GenerateContentConfig

# --- Configuration ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE_DIR)

API_KEY = "YOUR_GEMINI_API_KEY"
client = genai.Client(api_key=API_KEY)

PASSAGES_FILE = "human_annotation/data/passages.json"
PROMPT_FILE = "supplementary/extraction_prompt.txt"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODES = ["death_loops", "phantom_environment_bugs", "silent_regressions",
         "context_amnesia", "human_bail_out"]


def load_prompt():
    with open(PROMPT_FILE) as f:
        return f.read()


def extract_json_from_ollama(raw_text):
    """Robust JSON extraction from Ollama responses (handles preamble + code fences)."""
    cleaned = raw_text.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try code fence extraction
    fence_match = re.search(r'```(?:json)?\s*\n?(.*?)```', cleaned, re.DOTALL)
    if fence_match:
        try:
            return json.loads(fence_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Fallback: first { to last }
    start = cleaned.find('{')
    end = cleaned.rfind('}')
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError:
            pass

    return {"error": "JSON parse failed", "raw": raw_text[:300]}


def classify_ollama(text, model_id, prompt_template):
    """Send a passage to Ollama for classification."""
    prompt = prompt_template.replace("{transcript}", text)
    resp = requests.post(OLLAMA_URL, json={
        "model": model_id,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.0, "num_predict": 1500}
    }, timeout=180)
    raw = resp.json().get("response", "")
    return extract_json_from_ollama(raw)


def classify_gemini(text, prompt_template):
    """Send a passage to Gemini 2.5 Pro for classification."""
    prompt = prompt_template.replace("{transcript}", text)
    resp = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt,
        config=GenerateContentConfig(
            temperature=0.0,
            max_output_tokens=4096,
            top_p=1.0,
            response_mime_type="application/json"
        )
    )
    return json.loads(resp.text.strip())


def extract_binary(result):
    """Extract just the 5 binary occurred flags as a tuple."""
    if "error" in result or not result.get("failure_modes"):
        return None
    return tuple(
        1 if result["failure_modes"].get(m, {}).get("occurred", False) else 0
        for m in MODES
    )


def main():
    # --- Select 10 passages: stratified (4 positive_rich, 3 borderline, 3 negative) ---
    random.seed(77)
    with open(PASSAGES_FILE) as f:
        passages = json.load(f)

    by_stratum = {}
    for p in passages:
        s = p.get("stratum", "unknown")
        by_stratum.setdefault(s, []).append(p)

    sample = []
    for stratum, count in [("positive_rich", 4), ("borderline", 3), ("negative", 3)]:
        pool = by_stratum.get(stratum, [])
        sample.extend(random.sample(pool, min(count, len(pool))))

    print(f"Self-consistency sample: {len(sample)} passages")
    print(f"  IDs: {[p['id'] for p in sample]}\n")

    prompt_template = load_prompt()

    models = [
        {"name": "Llama 3.2 (3B)", "fn": lambda text: classify_ollama(text, "llama3.2", prompt_template)},
        {"name": "Llama 3.1 (8B)", "fn": lambda text: classify_ollama(text, "llama3.1:8b", prompt_template)},
        {"name": "Gemini 2.5 Pro", "fn": lambda text: classify_gemini(text, prompt_template)},
    ]

    output_dir = "results/self_consistency"
    os.makedirs(output_dir, exist_ok=True)

    all_results = {}
    NUM_RUNS = 3

    for model in models:
        model_name = model["name"]
        fn = model["fn"]
        consistent = 0
        inconsistent = 0
        details = []

        print(f"\n{'=' * 60}")
        print(f"  {model_name}: Self-consistency test ({NUM_RUNS} runs x {len(sample)} passages)")
        print(f"{'=' * 60}")

        for p in sample:
            pid = p["id"]
            text = p["passage_text"]
            runs = []

            print(f"  {pid}: ", end="", flush=True)

            for run_num in range(NUM_RUNS):
                try:
                    result = fn(text)
                    binary = extract_binary(result)
                    runs.append(binary)
                    print(f"run{run_num + 1}={'OK' if binary else 'ERR'} ", end="", flush=True)
                except Exception as e:
                    runs.append(None)
                    print(f"run{run_num + 1}=ERROR({str(e)[:30]}) ", end="", flush=True)

                # Rate limit: small delay between runs
                if "Gemini" in model_name:
                    time.sleep(3)
                else:
                    time.sleep(0.5)

            # Check consistency
            valid_runs = [r for r in runs if r is not None]
            is_consistent = len(set(valid_runs)) <= 1 if valid_runs else False

            if is_consistent:
                consistent += 1
                status = "CONSISTENT"
            else:
                inconsistent += 1
                status = "INCONSISTENT"
                # Show the differences
                unique = list(set(valid_runs))
                print(f"\n         Differences: {unique}", end="")

            print(f" -> {status}")

            details.append({
                "passage_id": pid,
                "youtube_id": p["youtube_id"],
                "runs": [list(r) if r else None for r in runs],
                "consistent": is_consistent,
                "valid_count": len(valid_runs)
            })

        total_tested = consistent + inconsistent
        rate = consistent / total_tested * 100 if total_tested > 0 else 0
        all_results[model_name] = {
            "consistent": consistent,
            "inconsistent": inconsistent,
            "total": total_tested,
            "rate": rate,
            "details": details
        }

        print(f"\n  {model_name}: {consistent}/{total_tested} consistent ({rate:.1f}%)")

    # --- Generate report ---
    report = "# Self-Consistency Check (Intra-Model Reliability)\n\n"
    report += f"**Date**: {time.strftime('%Y-%m-%d %H:%M')}\n"
    report += f"**Purpose**: Verify temperature=0.0 produces deterministic outputs\n"
    report += f"**Sample**: {len(sample)} passages x {NUM_RUNS} runs x {len(models)} models "
    report += f"= {len(sample) * NUM_RUNS * len(models)} total classifications\n"
    report += f"**Random seed**: 77 (stratified: 4 positive_rich, 3 borderline, 3 negative)\n\n"

    report += "## Summary\n\n"
    report += "| Model | Consistent | Total | Rate |\n|---|---|---|---|\n"
    all_consistent = True
    for name, data in all_results.items():
        c, t = data["consistent"], data["total"]
        report += f"| {name} | {c} | {t} | {c / t * 100:.1f}% |\n"
        if c < t:
            all_consistent = False

    report += "\n## Passage-Level Details\n\n"
    for name, data in all_results.items():
        report += f"\n### {name}\n\n"
        report += "| Passage | Run 1 | Run 2 | Run 3 | Consistent? |\n|---|---|---|---|---|\n"
        for d in data["details"]:
            runs_str = []
            for r in d["runs"]:
                if r is None:
                    runs_str.append("ERROR")
                else:
                    runs_str.append(str(r))
            status = "Yes" if d["consistent"] else "**NO**"
            report += f"| {d['passage_id']} | {runs_str[0]} | {runs_str[1]} | {runs_str[2]} | {status} |\n"

    report += "\n## Interpretation\n\n"
    if all_consistent:
        report += "All models produced identical binary classifications across all repeated runs, "
        report += "confirming that temperature=0.0 yields fully deterministic outputs. "
        report += "GPU floating-point non-determinism did not affect classification decisions.\n"
    else:
        # Find which models were inconsistent
        inconsistent_models = [n for n, d in all_results.items() if d["inconsistent"] > 0]
        report += f"Models with inconsistencies: {', '.join(inconsistent_models)}. "
        report += "While temperature=0.0 is intended to be deterministic, GPU floating-point "
        report += "non-determinism can produce variation at the token level. We report the "
        report += "consistency rate to quantify this effect.\n"

    report += "\n## Paper-Ready Sentence\n\n"
    if all_consistent:
        report += '> "To verify deterministic output at temperature=0.0, we ran 10 randomly selected '
        report += 'passages through each model three times. All three models (Llama 3B, Llama 8B, '
        report += 'and Gemini 2.5 Pro) produced identical binary classifications across repeated '
        report += 'runs (N=90 classification pairs), confirming intra-model reliability."\n'
    else:
        rates = [f"{n}: {d['rate']:.0f}%" for n, d in all_results.items()]
        report += f'> "Self-consistency at temperature=0.0 was {", ".join(rates)} '
        report += f'across {NUM_RUNS} repeated runs on 10 passages."\n'

    with open("results/self_consistency_report.md", "w") as f:
        f.write(report)

    with open(f"{output_dir}/raw_results.json", "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"\n{'=' * 60}")
    print(f"  FIX 3 COMPLETE")
    print(f"  Saved: results/self_consistency_report.md")
    print(f"  Saved: results/self_consistency/raw_results.json")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
