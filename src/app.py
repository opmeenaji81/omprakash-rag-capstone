import sys, time
from src.rag.audit import audit_contract

contract = sys.argv[1] if len(sys.argv) > 1 else "contract_01"
start = time.time()
for clause, (res, chunks) in audit_contract(contract).items():
    flag = "FOUND" if res.found else "none "
    print(f"[{flag}] {clause:12} chunks={chunks}")
    if res.found:
        print("   ", res.clause_text[:300].replace("\n", " "))
    print("    ->", res.explanation)
print(f"\n{time.time()-start:.0f}s")