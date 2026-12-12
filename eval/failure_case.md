# Failure Case: Clause detection judged too strictly, then too loosely

## 1. Failure 1: LLM too strict (prompt v0 → v1)

Prompt said "clearly present". On `contract_01`, `qwen3:4b` returned `none` for all 4 clause types, although the labels contain termination and lock_in text. Retrieval had found the right chunks (retrieval-only check: HIT), so the LLM's judgment was at fault.

**Fix:** loosened the rules ("ANY excerpt matching the definition, even partially").

| contract_01 | Before | After                            |
| ----------- | ------ | -------------------------------- |
| termination | none   | FOUND (60 days' notice sentence) |
| notice      | none   | FOUND                            |
| lock_in     | none   | none                             |
| Runtime     | 392s   | 232s                             |

## 2. Failure 2: Eval baseline (prompt v1)

Eval on 6 contracts × 3 clause types = 18 cases (deposit excluded: CUAD has no label).

- TP=6, FP=4, FN=5, TN=3 → **precision 0.60, recall 0.55**
- `lock_in`: missed 4 of 5 labelled cases.
- `termination`/`notice`: 4 false positives (related clauses, e.g. termination for breach, flagged as convenience).

## 3. Diagnosis

`scripts/check_retrieval.py` (no LLM) gave retrieval recall@3 = 18/23 (78%). For the 5 labelled `lock_in` eval cases, retrieval hit 4 of 5. So the labelled text was usually in the context, and the LLM did not accept it.
Label review: some CUAD lock_in labels are weak proxies (contract_05: a royalty-difference sentence; contract_09: redacted "\*\*\*" text about extensions). So part of the lock_in "recall loss" is label noise. Genuine LLM misses remain on contract_01, 02, 11.

## 4. Fix (prompt v2)

- Rewrote the `lock_in` definition to include plain initial-term and renewal sentences.
- Tightened `termination` to exclude breach and insolvency terminations.

## 5. Result

|                   | v1            | v2            |
| ----------------- | ------------- | ------------- |
| Precision         | 0.60          | 0.62          |
| Recall            | 0.55          | 0.45          |
| TP / FP / FN / TN | 6 / 4 / 5 / 3 | 5 / 3 / 6 / 4 |

Termination false positives dropped (contract_02 fixed), but tightening caused new misses (contract_05, contract_09), and `lock_in` stayed at 1 of 5 found. **Partial fix.**

## 6. Lessons and next steps

- Per-clause prompt tweaks trade precision against recall on a 4B model; they do not fix both.
- Likely limits: 3-chunk context, CPU-only `qwen3:4b`, and CUAD labels that are proxies for lock-in.
- Next: raise `k`, try `gemma3:4b`, add a per-clause few-shot example, and verify against hand-read labels.

Traces: Langfuse sessions `eval-v1` and `eval-v2`. Raw results: `eval/results_v1.json`, `eval/results_v2.json`.
