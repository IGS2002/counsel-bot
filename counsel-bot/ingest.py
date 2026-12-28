"""Reads data/docs, cuts the text into chunks and stores them with embeddings."""
import re
import chromadb, ollama
from chromadb.config import Settings
from pypdf import PdfReader
import config

def read(path):
    """Returns (metadata, text)."""
    if path.suffix == ".pdf":
        text = "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
        side = path.with_suffix(".meta")
        head = side.read_text(encoding="utf-8") if side.exists() else ""
    else:
        text, head = path.read_text(encoding="utf-8-sig"), ""
        if text.startswith("---"):
            _, head, text = text.split("---", 2)
    meta = {"id": path.stem, "title": path.stem, "category": "general", "type": "general", "source": "", "url": ""}
    for line in head.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, text

def clean(text):
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()

def chunk(text):
    chunks, start = [], 0
    while start < len(text):
        end = min(start + config.CHUNK_SIZE, len(text))
        if end < len(text):  # prefer to stop at a paragraph or sentence end
            cut = max(text.rfind("\n\n", start, end), text.rfind(". ", start, end))
            if cut > start + config.CHUNK_SIZE // 2:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = end - config.OVERLAP
        space = text.find(" ", start, end)
        start = space + 1 if space != -1 else start
    return chunks

def client():
    return chromadb.PersistentClient(path=config.DB, settings=Settings(anonymized_telemetry=False))

def main():
    db = client()
    try:
        db.delete_collection("docs")
    except Exception:
        pass  # first run: nothing to delete
    col = db.create_collection("docs", metadata={"hnsw:space": "cosine"})
    total, files = 0, [p for p in sorted(config.DOCS.iterdir()) if p.suffix in (".md", ".txt", ".pdf")]
    for path in files:
        meta, text = read(path)
        parts = chunk(clean(text))
        if not parts:
            print(f"WARNING: no text found in {path.name}")
            continue
        vectors = ollama.embed(model=config.EMBED_MODEL, input=["search_document: " + c for c in parts])["embeddings"]
        col.add(ids=[f"{path.name}-{i}" for i in range(len(parts))], documents=parts,
                embeddings=vectors, metadatas=[{**meta, "chunk": i} for i in range(len(parts))])
        total += len(parts)
        print(f"{path.name}: {len(parts)} chunks")
    print(f"TOTAL: {total} chunks from {len(files)} documents")
    for text in col.get(limit=2)["documents"]:
        print("--- sample chunk ---\n" + text[:300])

if __name__ == "__main__":
    main()
