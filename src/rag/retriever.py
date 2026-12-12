import json
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_classic.retrievers import EnsembleRetriever
from src import config

_embeddings = OllamaEmbeddings(model=config.EMBED_MODEL, base_url=config.OLLAMA_BASE_URL, keep_alive = 1800)
_vectorstore = Chroma(
    collection_name="contracts",
    embedding_function=_embeddings,
    persist_directory=config.CHROMA_DIR,
)

def _load_docs(contract):
    raw = json.load(open(config.CHUNKS_PATH, encoding="utf-8"))
    return [
        Document(page_content=r["text"], metadata=r["metadata"])
        for r in raw
        if r["metadata"]["contract"] == contract
    ]

def build_retriever(contract, k=4):
    docs = _load_docs(contract)
    bm25 = BM25Retriever.from_documents(docs)
    bm25.k = k
    dense = _vectorstore.as_retriever(
        search_kwargs={"k": k, "filter": {"contract": contract}}
    )
    return EnsembleRetriever(retrievers=[bm25, dense], weights=[0.5, 0.5])