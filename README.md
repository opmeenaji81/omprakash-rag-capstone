# Rental Lease & Contract Clause Auditor (RAG)

**Track:** RAG | **Pattern:** Hybrid Ensemble RAG (BM25 + Dense) | **LLM:** `qwen3:4b` (Ollama, `num_ctx=8192`) | **Embeddings:** `nomic-embed-text`

**Demo video (10 min):** <PASTE DRIVE LINK>

## Problem

Contracts are long, and key clauses (termination, notice period, lock-in) are easy to miss. This tool takes a contract and reports, per clause type, whether the clause exists and quotes the exact sentence.

## Architecture

1. `scripts/prepare_data.py`: downloads a 15-contract subset of CUAD plus ground-truth labels.
2. `src/rag/ingest.py`: chunks contracts (1000 chars, 150 overlap), builds a Chroma index and saves chunks for BM25.
3. `src/rag/retriever.py`: per-contract hybrid retriever (BM25 + Chroma, Reciprocal Rank Fusion).
4. `src/rag/audit.py`: retrieves top chunks per clause, and `qwen3:4b` returns structured JSON (`found`, `clause_text`, `explanation`).
5. Langfuse `CallbackHandler` traces every run (retriever spans, LLM spans, latency, tokens, session_id, tags).

## Run it

```
ollama pull qwen3:4b
ollama pull nomic-embed-text
pip install -r requirements.txt
cp .env.example .env        # add Langfuse keys
python scripts/prepare_data.py
python -m src.rag.ingest
python -m src.app contract_01
```

Evaluation: `python -m scripts.make_dataset` then `python -m eval.run_eval` (about 25 min on CPU).

## Evaluation (6 contracts x 3 clause types = 18 cases, vs CUAD labels)

| Prompt | Precision | Recall | TP/FP/FN/TN |
| ------ | --------- | ------ | ----------- |
| v1     | 0.60      | 0.55   | 6/4/5/3     |
| v2     | 0.62      | 0.45   | 5/3/6/4     |

Retrieval-only check (no LLM): recall@3 = 18/23 (78%).
Failure-to-fix write-up: [`eval/failure_case.md`](eval/failure_case.md). Raw results: `eval/results_v1.json`, `eval/results_v2.json`.

## Langfuse proof

Screenshots are in `docs/langfuse_traces/` (dashboard, tracing table, trace tree, sessions `eval-v1` / `eval-v2`, scores).

![dashboard](docs/langfuse_traces/01_dashboard.png)

## Limitations

- CUAD has no security-deposit label, so deposit is not evaluated (the pipeline still supports it).
- `lock_in` labels in CUAD are proxies (Renewal Term, Minimum Commitment) and are partly noisy.
- 3-chunk context and a CPU-only 4B model limit accuracy and speed (about 60s per clause).
- Eval covers 6 contracts to fit CPU time.
- Next steps: larger k, few-shot examples, `gemma3:4b` comparison, tenancy-agreement deposit labels.
