import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")

LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:4b")
EMBED_MODEL = "nomic-embed-text" 
CHROMA_DIR = "chroma_db" 
CONTRACTS_DIR = "data/contracts"
CHUNKS_PATH = "data/chunks.json"