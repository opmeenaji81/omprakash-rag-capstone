import json, time
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from src.rag.audit import audit_clause

lf = get_client()
items = json.load(open("eval/dataset.json"))
handler = CallbackHandler()
tp = fp = fn = tn = 0
rows = []

for it in items:
    cfg = {"callbacks": [handler], "metadata": {
        "langfuse_session_id": "eval-v1",
        "langfuse_tags": ["eval", "prompt-v2", it["contract"], it["clause"]]}}
    t = time.time()
    res, _ = audit_clause(it["contract"], it["clause"], cfg)
    exp, got = it["expected_found"], res.found
    tp += exp and got
    fp += (not exp) and got
    fn += exp and (not got)
    tn += (not exp) and (not got)
    rows.append({**it, "got_found": got})
    print(f'{it["contract"]} {it["clause"]:11} expected={exp} got={got} ({time.time()-t:.0f}s)', flush=True)

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
print(f"\nTP={tp} FP={fp} FN={fn} TN={tn}")
print(f"precision={precision:.2f} recall={recall:.2f}")

lf.create_score(name="precision", value=precision, data_type="NUMERIC", session_id="eval-v1")
lf.create_score(name="recall", value=recall, data_type="NUMERIC", session_id="eval-v1")
json.dump(rows, open("eval/results.json", "w"), indent=2)
lf.flush()