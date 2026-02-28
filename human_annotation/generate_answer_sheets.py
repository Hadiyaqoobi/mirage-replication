#!/usr/bin/env python3
"""Generate readable markdown files showing each coder's answers per passage."""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
RESULTS = os.path.join(BASE, "results")

MODE_LABELS = {
    "death_loops": "Death Loops",
    "phantom_environment_bugs": "Phantom Env Bugs",
    "silent_regressions": "Silent Regressions",
    "context_amnesia": "Context Amnesia",
    "human_bail_out": "Human Bail-Out",
}
MODES = list(MODE_LABELS.keys())

with open(os.path.join(DATA, "passages.json"), "r", encoding="utf-8") as f:
    passages = json.load(f)
pid_map = {p["id"]: p for p in passages}

for coder in ["coder1", "coder2"]:
    ann_path = os.path.join(DATA, f"annotations_{coder}.json")
    if not os.path.exists(ann_path):
        print(f"Skipping {coder} — no file")
        continue

    with open(ann_path, "r", encoding="utf-8") as f:
        anns = json.load(f)

    label = "Coder 1" if coder == "coder1" else "Coder 2"
    out_path = os.path.join(RESULTS, f"{coder}_answers.md")

    with open(out_path, "w", encoding="utf-8") as out:
        out.write(f"# {label} Annotations\n\n")
        out.write(f"**Total passages**: {len(anns)}/75\n\n---\n\n")

        for pid in sorted(anns.keys(), key=lambda x: int(x[1:])):
            a = anns[pid]
            p = pid_map.get(pid, {})
            title = p.get("title", "Unknown")
            stratum = p.get("stratum", "?")
            conf = a.get("confidence", "?")
            time_s = a.get("time_spent_seconds", 0)

            out.write(f"## {pid}: {title}\n\n")
            out.write(f"**Stratum**: {stratum} | **Confidence**: {conf} | **Time**: {time_s}s\n\n")
            out.write("| Mode | AI Said | Human | Status | Evidence |\n")
            out.write("|---|---|---|---|---|\n")

            for m in MODES:
                md = a.get(m, {})
                pf = p.get("prefill", {}).get(m, {})
                ai_said = "Present" if pf.get("present", 0) == 1 else "Absent"
                human = "Present" if md.get("present", 0) == 1 else "Absent"
                status = md.get("status", "?")
                evidence = md.get("evidence", "").replace("|", "/").replace("\n", " ")
                if len(evidence) > 100:
                    evidence = evidence[:100] + "..."
                out.write(f"| {MODE_LABELS[m]} | {ai_said} | {human} | {status} | {evidence} |\n")

            notes = a.get("notes", "")
            if notes:
                out.write(f"\n**Notes**: {notes}\n")
            out.write("\n---\n\n")

    print(f"Wrote {out_path} ({len(anns)} passages)")
