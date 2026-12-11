from src.rag.retriever import build_retriever

r = build_retriever("contract_01")
for q in ["termination for convenience", "notice period to terminate renewal", "minimum commitment"]:
    print("\n==", q)
    for d in r.invoke(q)[:3]:
        print("-", d.metadata["chunk_id"], d.page_content[:200].replace("\n", " "))