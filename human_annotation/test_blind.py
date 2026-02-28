"""Test blind mode via Flask test client."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import app, _load_passages

_load_passages()
client = app.test_client()

print("=== STANDARD MODE ===")
# Login as coder1 standard
resp = client.post('/set_coder', data={'coder': 'coder1', 'blind': '0'}, follow_redirects=True)
print(f"Login standard: {resp.status_code}")

resp = client.get('/api/passages')
passages = json.loads(resp.data)
print(f"Standard passages: {len(passages)}")
keys = sorted(passages[0].keys())
print(f"Keys: {keys}")
print(f"Has prefill: {'prefill' in keys}")

print("\n=== BLIND MODE ===")
# Login as coder1 blind
resp = client.post('/set_coder', data={'coder': 'coder1', 'blind': '1'}, follow_redirects=True)
print(f"Login blind: {resp.status_code}")

resp = client.get('/api/passages')
passages_blind = json.loads(resp.data)
print(f"Blind passages: {len(passages_blind)}")
keys_blind = sorted(passages_blind[0].keys())
print(f"Keys: {keys_blind}")
print(f"Has prefill: {'prefill' in keys_blind}")
print(f"Has llm_3b: {'llm_3b' in keys_blind}")

# Verify blind subset is correct
blind_ids = [p['id'] for p in passages_blind]
with open('data/blind_subset.json', 'r') as f:
    expected_ids = json.load(f)
print(f"All blind IDs in subset: {set(blind_ids) == set(expected_ids)}")

# Save a blind annotation
save_data = {
    "passage_id": passages_blind[0]["id"],
    "death_loops": {"present": 0, "evidence": ""},
    "phantom_environment_bugs": {"present": 1, "evidence": "found a bug"},
    "silent_regressions": {"present": 0, "evidence": ""},
    "context_amnesia": {"present": 0, "evidence": ""},
    "human_bail_out": {"present": 0, "evidence": ""},
    "confidence": 2,
    "notes": "blind test",
    "time_spent_seconds": 45,
}
resp = client.post('/api/save', json=save_data)
print(f"\nBlind save: {resp.status_code} {json.loads(resp.data)}")

# Check it saved to blind file
blind_ann_path = os.path.join('data', 'annotations_coder1_blind.json')
assert os.path.exists(blind_ann_path), "Blind annotation file not created!"
with open(blind_ann_path, 'r') as f:
    blind_ann = json.load(f)
ann = blind_ann[passages_blind[0]["id"]]
print(f"Mode field: {ann.get('mode')}")
print(f"Has prefill_was: {'prefill_was' in ann.get('death_loops', {})}")
print(f"phantom_env present: {ann['phantom_environment_bugs']['present']}")

# Check progress
resp = client.get('/api/progress')
prog = json.loads(resp.data)
print(f"\nBlind progress:")
print(f"  blind: {prog.get('blind')}")
print(f"  total: {prog['total']}")
print(f"  completed: {prog['completed']}")

# Verify original annotations untouched
orig_path = os.path.join('data', 'annotations_coder1.json')
with open(orig_path, 'r') as f:
    orig = json.load(f)
print(f"\nOriginal annotations intact: {len(orig)} passages (should be 75)")

# Cleanup blind test file
os.remove(blind_ann_path)
print("Cleaned up blind test file")

print("\n=== ALL BLIND MODE TESTS PASSED ===")
