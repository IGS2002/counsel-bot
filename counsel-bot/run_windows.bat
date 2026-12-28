@echo off
cd /d %~dp0
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt || goto :end
ollama pull nomic-embed-text || goto :end
python ingest.py || goto :end
streamlit run app.py
:end
pause
