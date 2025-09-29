backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/company
uvicorn backend.main:app --reload
 

 frontend
cd frontend
npm i
npm start
