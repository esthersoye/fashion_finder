@echo off
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

python database\initialise_db.py
python database\populate_db.py

echo Setup complete. Start the app with: flask --app fashion_finder run
