import json
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from src import config

def load_chunks():
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = []
    for path in sorted(Path(config.CONTRACTS_DIR).glob("*.txt")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for i, piece in enumerate(splitter.split_text(text)):
            chunks.append(Document(
                page_content=piece,
                metadata={"contract": path.stem, "chunk_id": i},
            ))
    return chunks

def main():
    chunks = load_chunks()
    print(f"{len(chunks)} chunks from contracts")

    # save chunks so BM25 can be rebuilt without re-reading files
    Path(config.CHUNKS_PATH).write_text(
        json.dumps([{"text": c.page_content, "metadata": c.metadata} for c in chunks]),
        encoding="utf-8",
    )

    embeddings = OllamaEmbeddings(model=config.EMBED_MODEL, base_url=config.OLLAMA_BASE_URL)
    Chroma.from_documents(
        chunks, embeddings, persist_directory=config.CHROMA_DIR,
        collection_name="contracts",
    )
    print("Chroma index built")

if __name__ == "__main__":
    main()