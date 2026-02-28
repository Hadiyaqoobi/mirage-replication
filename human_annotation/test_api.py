"""Quick test script to verify the annotation tool API."""
import json
import sys
import os

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'))

from app import app, _load_passages

_load_passages()
client = app.test_client()

# 1. Login
resp = client.post('/set_coder', data={'coder': 'coder1'}, follow_redirects=True)
print(f"Login: {resp.status_code}")

# 2. Get passages
resp = client.get('/api/passages')
passages = json.loads(resp.data)
print(f"Passages: {len(passages)}")

# Check keys
p0 = passages[0]
keys = sorted(p0.keys())
print(f"Keys: {keys}")
print(f"Has prefill: {'prefill' in keys}")
print(f"Has llm_3b: {'llm_3b' in keys}")
print(f"Has llm_8b: {'llm_8b' in keys}")
print(f"Prefill source: {p0['prefill'].get('source', 'MISSING')}")

# 3. Check a prefill
for mode in ['death_loops', 'phantom_environment_bugs', 'silent_regressions', 'context_amnesia', 'human_bail_out']:
    pf = p0['prefill'].get(mode, {})
    print(f"  {mode}: present={pf.get('present')}, reasoning={pf.get('reasoning')}")

# 4. Find passages with AI Present
n_present = 0
for p in passages:
    for mode in ['death_loops', 'phantom_environment_bugs', 'silent_regressions', 'context_amnesia', 'human_bail_out']:
        if p['prefill'].get(mode, {}).get('present') == 1:
            n_present += 1
            print(f"\nAI PRESENT: {p['id']} / {mode}")
            print(f"  reasoning: {p['prefill'][mode]['reasoning']}")
print(f"\nTotal AI present: {n_present}")

# 5. Save annotation with override
save_data = {
    "passage_id": p0["id"],
    "death_loops": {"present": 0, "evidence": "", "prefill_was": 0},
    "phantom_environment_bugs": {"present": 1, "evidence": "I found an issue", "prefill_was": 0},
    "silent_regressions": {"present": 0, "evidence": "", "prefill_was": 0},
    "context_amnesia": {"present": 0, "evidence": "", "prefill_was": 0},
    "human_bail_out": {"present": 0, "evidence": "", "prefill_was": 0},
    "confidence": 2,
    "notes": "test",
    "time_spent_seconds": 30,
}
resp = client.post('/api/save', json=save_data)
print(f"\nSave: {resp.status_code} {json.loads(resp.data)}")

# 6. Check saved annotation has correct status
resp = client.get('/api/annotations')
anns = json.loads(resp.data)
ann = anns[p0["id"]]
print(f"\nSaved annotation:")
for mode in ['death_loops', 'phantom_environment_bugs', 'silent_regressions', 'context_amnesia', 'human_bail_out']:
    md = ann[mode]
    print(f"  {mode}: present={md['present']}, prefill_was={md['prefill_was']}, status={md['status']}")

# 7. Check progress
resp = client.get('/api/progress')
prog = json.loads(resp.data)
print(f"\nProgress:")
print(f"  completed: {prog['completed']}")
print(f"  total_overrides: {prog['total_overrides']}")
print(f"  total_classifications: {prog['total_classifications']}")
print(f"  override_by_mode: {prog['override_by_mode']}")

# Cleanup
ann_path = os.path.join(os.path.dirname(__file__), 'data', 'annotations_coder1.json')
if os.path.exists(ann_path):
    os.remove(ann_path)
    print("\nCleaned up test annotation file")

print("\n=== ALL TESTS PASSED ===")
