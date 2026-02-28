#!/usr/bin/env python3
"""
prepare_data.py — Enrich passage_metadata.json with 8B + Gemini Pro classifications.
Reads passage_metadata.json + reclassified_8b/*.json + frontier_results/gemini_25_pro/*.json
→ writes data/passages.json
"""
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)

MODES = [
    "death_loops", "phantom_environment_bugs", "silent_regressions",
    "context_amnesia", "human_bail_out"
]

# Mapping from failure mode key → reasoning field keys in Gemini JSON
REASONING_FIELDS = {
    "death_loops": ["trigger_error_signature"],
    "phantom_environment_bugs": ["root_cause"],
    "silent_regressions": ["description", "architectural_layer_broken"],
    "context_amnesia": ["what_was_forgotten"],
    "human_bail_out": ["exact_reason_for_takeover", "developer_frustration_quote"],
}


def load_8b_classifications():
    """Load all 8B LLM classifications from reclassified_8b/ directory."""
    dir_8b = os.path.join(PARENT_DIR, "reclassified_8b")
    classifications = {}
    if not os.path.isdir(dir_8b):
        print(f"WARNING: {dir_8b} not found, 8B classifications will be empty")
        return classifications

    for fname in os.listdir(dir_8b):
        if not fname.endswith(".json"):
            continue
        youtube_id = fname.replace(".json", "")
        fpath = os.path.join(dir_8b, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            fm = data.get("failure_modes", {})
            classifications[youtube_id] = {}
            for mode in MODES:
                classifications[youtube_id][mode] = fm.get(mode, {}).get("occurred", False)
        except Exception as e:
            print(f"WARNING: Could not parse {fname}: {e}")
    return classifications


def load_gemini_pro_classifications():
    """Load Gemini 2.5 Pro classifications. Falls back to Flash if Pro not available."""
    # Try Pro first, then Flash
    for model_dir, source_name in [
        ("gemini_25_pro", "gemini_25_pro"),
        ("gemini_25_flash", "gemini_25_flash"),
    ]:
        dir_path = os.path.join(PARENT_DIR, "frontier_results", model_dir)
        if os.path.isdir(dir_path):
            print(f"Using Gemini classifications from: {dir_path}")
            break
    else:
        print("WARNING: No Gemini frontier results found")
        return {}, "none"

    classifications = {}
    for fname in os.listdir(dir_path):
        if not fname.endswith(".json"):
            continue
        youtube_id = fname.replace(".json", "")
        fpath = os.path.join(dir_path, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            fm = data.get("failure_modes", {})
            prefill = {"source": source_name}

            for mode in MODES:
                mode_data = fm.get(mode, {})
                occurred = mode_data.get("occurred", False)

                # Extract reasoning from mode-specific fields
                reasoning_parts = []
                for field in REASONING_FIELDS.get(mode, []):
                    val = mode_data.get(field)
                    if val:
                        reasoning_parts.append(str(val))
                reasoning = "; ".join(reasoning_parts) if reasoning_parts else None

                prefill[mode] = {
                    "present": 1 if occurred else 0,
                    "reasoning": reasoning,
                }

            classifications[youtube_id] = prefill
        except Exception as e:
            print(f"WARNING: Could not parse Gemini {fname}: {e}")
    return classifications, source_name


def main():
    # Load existing passage metadata
    pm_path = os.path.join(BASE_DIR, "passage_metadata.json")
    with open(pm_path, "r", encoding="utf-8") as f:
        passages = json.load(f)

    # Load classifications
    cls_8b = load_8b_classifications()
    gemini_cls, gemini_source = load_gemini_pro_classifications()

    # Enrich each passage
    enriched = []
    n_gemini_matched = 0

    for p in passages:
        yt_id = p["youtube_id"]

        # Normalize 3B classification keys
        llm_3b_raw = p.get("llm_3b_classifications", {})
        llm_3b = {mode: llm_3b_raw.get(mode, False) for mode in MODES}

        # Normalize dictionary classification keys
        dict_raw = p.get("dict_classifications", {})
        dict_key_map = {
            "death_loops": "repetitive_failure",
            "phantom_environment_bugs": "environment_issues",
            "silent_regressions": "silent_breakage",
            "context_amnesia": "context_loss",
            "human_bail_out": "trust_loss",
        }
        dict_cls = {mode: dict_raw.get(dict_key_map[mode], False) for mode in MODES}

        # Get 8B classifications
        llm_8b = cls_8b.get(yt_id, {mode: False for mode in MODES})

        # Get Gemini prefill
        prefill = gemini_cls.get(yt_id, None)
        if prefill:
            n_gemini_matched += 1
        else:
            # Create empty prefill
            prefill = {"source": gemini_source}
            for mode in MODES:
                prefill[mode] = {"present": 0, "reasoning": None}

        enriched.append({
            "id": p["passage_id"],
            "youtube_id": yt_id,
            "title": p["title"],
            "stratum": p["stratum"],
            "word_count": p["word_count"],
            "passage_start_word": p["passage_start_word"],
            "passage_text": p["passage_text"],
            "llm_3b": llm_3b,
            "llm_8b": llm_8b,
            "dict_cls": dict_cls,
            "prefill": prefill,
        })

    # Write enriched data
    out_path = os.path.join(BASE_DIR, "data", "passages.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2, ensure_ascii=False)

    print(f"\nWrote {len(enriched)} passages to {out_path}")

    # Summary stats
    strata = {}
    for p in enriched:
        s = p["stratum"]
        strata[s] = strata.get(s, 0) + 1
    for s, c in sorted(strata.items()):
        print(f"  {s}: {c}")

    n_8b = sum(1 for p in enriched if p["youtube_id"] in cls_8b)
    print(f"  8B classifications matched: {n_8b}/{len(enriched)}")
    print(f"  Gemini Pro matched: {n_gemini_matched}/{len(enriched)}")

    # Count Gemini positives
    for mode in MODES:
        n_pos = sum(1 for p in enriched if p["prefill"][mode]["present"] == 1)
        print(f"  Gemini {mode}: {n_pos} present")


if __name__ == "__main__":
    main()
