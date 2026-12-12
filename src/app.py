import sys, time
from langfuse.langchain import CallbackHandler
from langfuse import get_client
from src.rag.audit import audit_contract

contract = sys.argv[1] if len(sys.argv) > 1 else "contract_01"
handler = CallbackHandler()
run_config = {
    "callbacks": [handler],
    "metadata": {
        "langfuse_session_id": f"audit-{contract}",
        "langfuse_tags": ["rag", "prompt-v1", contract],
    },
}
start = time.time()
for clause, (res, chunks) in audit_contract(contract, run_config).items():
    flag = "FOUND" if res.found else "none "
    print(f"[{flag}] {clause:12} chunks={chunks}")
    if res.found:
        print("   ", res.clause_text[:300].replace("\n", " "))
    print("    ->", res.explanation)
print(f"\n{time.time()-start:.0f}s")
get_client().flush()