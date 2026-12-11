import json, re
from src import prompts
from src.rag.retriever import build_retriever

def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip()

labels = json.load(open("data/labels.json", encoding="utf-8"))
hits = total = 0
for contract, clauses in labels.items():
    r = build_retriever(contract)
    for clause, spans in clauses.items():
        if not spans:
            continue
        seen = {}
        for q in prompts.CLAUSES[clause]["queries"]:
            for d in r.invoke(q):
                seen.setdefault(d.metadata["chunk_id"], d)
        text = norm(" ".join(d.page_content for d in list(seen.values())[:3]))
        ok = any(norm(s)[:60] in text for s in spans)
        total += 1
        hits += ok
        print(contract, clause, "HIT" if ok else "MISS")
print(f"\nretrieval recall@3: {hits}/{total}")