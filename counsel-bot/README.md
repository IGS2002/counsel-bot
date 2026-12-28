# Ontology-enhanced RAG student support chatbot
Preliminary information only. Not a counsellor or emergency service.

## Run
Needs Python 3.11 or 3.12 and Ollama with `gemma4:e4b`.
Windows: double-click `run_windows.bat`. Or in the VS Code terminal:

    python -m venv .venv
    .venv\Scripts\activate          (Mac/Linux: source .venv/bin/activate)
    pip install -r requirements.txt
    ollama pull nomic-embed-text
    python ingest.py
    streamlit run app.py

Other commands: `python -m pytest`, `python evaluate.py`, `python summarise.py`, `python draw_ontology.py`

## Files
app.py (screen), pipeline.py (order of steps), ontology.py and ontology/counsel.ttl, ingest.py, rag.py, config.py, data/docs, tests, results

## Before real use
- The documents in data/docs are SAMPLE texts. Replace them with real, permitted documents, then run ingest.py.
- Replace PLACEHOLDER contacts in counsel.ttl and verify the helplines. Update document titles there.
- Fee, date and contact questions are answered only from `type: institutional` documents.
- Crisis detection is keyword based and English only, so it can miss risk.

## Sources and AI assistance
List your document sources and licences here. Code drafted with AI assistance (Claude); edit to describe your own use.
