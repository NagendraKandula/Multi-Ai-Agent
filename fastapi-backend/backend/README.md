# Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add OLLAMA_API_KEY
uvicorn app.main:app --reload --port 4000
