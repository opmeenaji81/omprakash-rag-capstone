import sys, time
from langfuse.langchain import CallbackHandler
from langfuse import get_client
from src import prompts
from src.rag.audit import audit_contract, audit_clause

contract = sys.argv[1] if len(sys.argv) > 1 else "contract_01"
only = sys.argv[2] if len(sys.argv) > 2 else None

handler = CallbackHandler()
run_config = {
    "callbacks": [handler],
    "metadata": {
        "langfuse_session_id": f"audit-{contract}",
        "langfuse_tags": ["rag", f"prompt-{prompts.PROMPT_VERSION}", contract],
    },
}
start = time.time()
results = ({only: audit_clause(contract, only, run_config)} if only
           else audit_contract(contract, run_config))
for clause, (res, chunks) in results.items():
    flag = "FOUND" if res.found else "none "
    print(f"[{flag}] {clause:12} chunks={chunks}")
    if res.found:
        print("   ", res.clause_text[:300].replace("\n", " "))
    print("    ->", res.explanation)
print(f"\n{time.time()-start:.0f}s")
get_client().flush()