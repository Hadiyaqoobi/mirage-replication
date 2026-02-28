#!/usr/bin/env python3
"""
app.py — Flask server for human annotation tool.
Supports both Standard (AI pre-filled) and Blind (no AI) modes.
Run: python app.py
Then open http://localhost:5000
"""
import json
import os
import random
from datetime import datetime, timezone

from flask import (Flask, jsonify, redirect, render_template, request,
                   send_file, session, url_for)

app = Flask(__name__)
app.secret_key = "ytintel-annotation-2026-irr-study"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PASSAGES_FILE = os.path.join(DATA_DIR, "passages.json")
BLIND_SUBSET_FILE = os.path.join(DATA_DIR, "blind_subset.json")

MODES = ["death_loops", "phantom_environment_bugs", "silent_regressions",
         "context_amnesia", "human_bail_out"]

# ── Load passages at startup ──────────────────────────────────────────────
_passages = []
_passages_by_id = {}
_blind_subset_ids = []


def _load_passages():
    global _passages, _passages_by_id, _blind_subset_ids
    with open(PASSAGES_FILE, "r", encoding="utf-8") as f:
        _passages = json.load(f)
    _passages_by_id = {p["id"]: p for p in _passages}
    if os.path.exists(BLIND_SUBSET_FILE):
        with open(BLIND_SUBSET_FILE, "r", encoding="utf-8") as f:
            _blind_subset_ids = json.load(f)
        print(f"Loaded blind subset: {len(_blind_subset_ids)} passages")


# ── Helpers ───────────────────────────────────────────────────────────────

def _get_coder():
    return session.get("coder")


def _is_blind():
    return session.get("blind", False)


def _annotations_path(coder):
    suffix = "_blind" if _is_blind() else ""
    return os.path.join(DATA_DIR, f"annotations_{coder}{suffix}.json")


def _load_annotations(coder):
    path = _annotations_path(coder)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_annotations(coder, data):
    path = _annotations_path(coder)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _passage_order(coder):
    """Return passage IDs in a randomized order seeded by coder."""
    if _is_blind():
        ids = list(_blind_subset_ids)
        rng = random.Random(hash(coder) + 99)
    else:
        ids = [p["id"] for p in _passages]
        seed = 42 if coder == "coder1" else 137
        rng = random.Random(seed)
    rng.shuffle(ids)
    return ids


def _strip_labels(passage):
    """Return passage with prefill data but WITHOUT 3B/8B/dict labels."""
    return {
        "id": passage["id"],
        "youtube_id": passage["youtube_id"],
        "title": passage["title"],
        "stratum": passage["stratum"],
        "word_count": passage["word_count"],
        "passage_start_word": passage["passage_start_word"],
        "passage_text": passage["passage_text"],
        "prefill": passage.get("prefill", {}),
    }


def _strip_all(passage):
    """Return passage with NO AI data at all (for blind mode)."""
    return {
        "id": passage["id"],
        "youtube_id": passage["youtube_id"],
        "title": passage["title"],
        "stratum": passage["stratum"],
        "word_count": passage["word_count"],
        "passage_start_word": passage["passage_start_word"],
        "passage_text": passage["passage_text"],
    }


# ── Routes ────────────────────────────────────────────────────────────────

@app.route("/")
def login():
    return render_template("login.html")


@app.route("/set_coder", methods=["POST"])
def set_coder():
    coder = request.form.get("coder")
    if coder not in ("coder1", "coder2"):
        return redirect(url_for("login"))
    blind = request.form.get("blind") == "1"
    session["coder"] = coder
    session["blind"] = blind
    return redirect(url_for("annotate"))


@app.route("/logout")
def logout():
    session.pop("coder", None)
    session.pop("blind", None)
    return redirect(url_for("login"))


@app.route("/annotate")
def annotate():
    coder = _get_coder()
    if not coder:
        return redirect(url_for("login"))
    return render_template("annotate.html", coder=coder, blind=_is_blind())


@app.route("/annotate/<passage_id>")
def annotate_passage(passage_id):
    coder = _get_coder()
    if not coder:
        return redirect(url_for("login"))
    return render_template("annotate.html", coder=coder, blind=_is_blind(),
                           jump_to=passage_id)


@app.route("/progress")
def progress():
    coder = _get_coder()
    if not coder:
        return redirect(url_for("login"))
    return render_template("progress.html", coder=coder, blind=_is_blind())


# ── API Endpoints ─────────────────────────────────────────────────────────

@app.route("/api/passages")
def api_passages():
    """Return passages. Blind mode: subset only, no prefill. Standard: all with prefill."""
    coder = _get_coder()
    if not coder:
        return jsonify({"error": "Not logged in"}), 401

    order = _passage_order(coder)
    if _is_blind():
        ordered = [_strip_all(_passages_by_id[pid]) for pid in order
                   if pid in _passages_by_id]
    else:
        ordered = [_strip_labels(_passages_by_id[pid]) for pid in order]
    return jsonify(ordered)


@app.route("/api/save", methods=["POST"])
def api_save():
    """Save a single annotation. Auto-called on every interaction."""
    coder = _get_coder()
    if not coder:
        return jsonify({"error": "Not logged in"}), 401

    data = request.get_json()
    if not data or "passage_id" not in data:
        return jsonify({"error": "Missing passage_id"}), 400

    pid = data["passage_id"]
    annotations = _load_annotations(coder)
    blind = _is_blind()

    ann = {
        "passage_id": pid,
        "coder": coder,
        "mode": "blind" if blind else "standard",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "confidence": data.get("confidence", 0),
        "notes": data.get("notes", ""),
        "time_spent_seconds": data.get("time_spent_seconds", 0),
    }
    for mode in MODES:
        mode_data = data.get(mode, {})
        present = mode_data.get("present", 0)
        if blind:
            ann[mode] = {
                "present": present,
                "evidence": mode_data.get("evidence", ""),
            }
        else:
            prefill_was = mode_data.get("prefill_was", 0)
            ann[mode] = {
                "present": present,
                "evidence": mode_data.get("evidence", ""),
                "prefill_was": prefill_was,
                "status": "confirmed" if present == prefill_was else "overridden",
            }
    annotations[pid] = ann
    _save_annotations(coder, annotations)
    return jsonify({"ok": True})


@app.route("/api/annotations")
def api_annotations():
    """Return all of this coder's annotations (for current mode)."""
    coder = _get_coder()
    if not coder:
        return jsonify({"error": "Not logged in"}), 401
    return jsonify(_load_annotations(coder))


@app.route("/api/progress")
def api_progress():
    """Return completion stats for current coder and mode."""
    coder = _get_coder()
    if not coder:
        return jsonify({"error": "Not logged in"}), 401

    annotations = _load_annotations(coder)
    blind = _is_blind()
    total = len(_blind_subset_ids) if blind else len(_passages)
    completed = len(annotations)

    mode_stats = {}
    confidences = []
    times = []
    total_classifications = 0
    total_overrides = 0
    override_by_mode = {}

    for pid, ann in annotations.items():
        conf = ann.get("confidence", 0)
        if conf > 0:
            confidences.append(conf)
        t = ann.get("time_spent_seconds", 0)
        if t > 0:
            times.append(t)
        for mode in MODES:
            if mode not in mode_stats:
                mode_stats[mode] = {"present": 0, "absent": 0}
            if mode not in override_by_mode:
                override_by_mode[mode] = 0
            mode_data = ann.get(mode, {})
            if mode_data.get("present", 0) == 1:
                mode_stats[mode]["present"] += 1
            else:
                mode_stats[mode]["absent"] += 1
            total_classifications += 1
            if not blind and mode_data.get("status") == "overridden":
                total_overrides += 1
                override_by_mode[mode] += 1

    avg_confidence = sum(confidences) / len(confidences) if confidences else 0
    avg_time = sum(times) / len(times) if times else 0

    result = {
        "coder": coder,
        "blind": blind,
        "total": total,
        "completed": completed,
        "mode_stats": mode_stats,
        "avg_confidence": round(avg_confidence, 2),
        "avg_time_seconds": round(avg_time, 1),
    }
    if not blind:
        result["total_classifications"] = total_classifications
        result["total_overrides"] = total_overrides
        result["override_by_mode"] = override_by_mode
    return jsonify(result)


@app.route("/api/export")
def api_export():
    """Download current coder's annotations as JSON file."""
    coder = _get_coder()
    if not coder:
        return jsonify({"error": "Not logged in"}), 401
    path = _annotations_path(coder)
    if not os.path.exists(path):
        return jsonify({"error": "No annotations yet"}), 404
    suffix = "_blind" if _is_blind() else ""
    return send_file(path, as_attachment=True,
                     download_name=f"annotations_{coder}{suffix}.json",
                     mimetype="application/json")


# ── Startup ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not os.path.exists(PASSAGES_FILE):
        print("ERROR: data/passages.json not found!")
        print("Run 'python prepare_data.py' first to generate it.")
        exit(1)
    _load_passages()
    print(f"Loaded {len(_passages)} passages")
    app.run(debug=True, port=5000)
else:
    # For production / import
    if os.path.exists(PASSAGES_FILE):
        _load_passages()
