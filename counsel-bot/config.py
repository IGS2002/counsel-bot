from pathlib import Path
ROOT = Path(__file__).parent
DOCS = ROOT / "data" / "docs"
DB = str(ROOT / "chroma_db")
TTL = ROOT / "ontology" / "counsel.ttl"
CHAT_MODEL = "gemma4:e4b"
EMBED_MODEL = "nomic-embed-text"
OPTIONS = {"temperature": 0.2, "num_ctx": 2048, "num_predict": 300}
CHUNK_SIZE, OVERLAP = 800, 120
CANDIDATES, TOP_K, BONUS = 10, 4, 0.05
MAX_DISTANCE = 0.45   # tune this (see the guide, Step C)
