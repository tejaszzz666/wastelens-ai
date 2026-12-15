@echo off
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cd frontend
call npm install
cd ..
python scripts\generate_docs.py
echo WasteLens AI setup complete.
