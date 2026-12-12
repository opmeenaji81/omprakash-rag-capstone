from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from src import config, prompts
from src.rag.retriever import build_retriever

class ClauseResult(BaseModel):
    found: bool
    clause_text: str = ""
    explanation: str = ""

_llm = ChatOllama(
    model=config.LLM_MODEL,
    base_url=config.OLLAMA_BASE_URL,
    num_ctx=8192,
    temperature=0,
    reasoning=False,
    num_predict= 150,
    keep_alive = "30m",
)
_chain = ChatPromptTemplate.from_template(prompts.SYSTEM_PROMPT) | _llm.with_structured_output(ClauseResult)

def audit_clause(contract, clause_type, run_config=None):
    spec = prompts.CLAUSES[clause_type]
    retriever = build_retriever(contract)
    seen = {}
    for q in spec["queries"]:
        for d in retriever.invoke(q, config=run_config):
            seen.setdefault(d.metadata["chunk_id"], d)
    docs = list(seen.values())[:3]
    context = "\n\n".join(f"[chunk {d.metadata['chunk_id']}]\n{d.page_content}" for d in docs)
    result = _chain.invoke(
        {"clause_name": spec["name"], "definition": spec["definition"], "context": context},
        config=run_config,
    )
    return result, [d.metadata["chunk_id"] for d in docs]

def audit_contract(contract, run_config=None):
    return {c: audit_clause(contract, c, run_config) for c in prompts.CLAUSES}