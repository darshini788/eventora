# EVENTORA — College Event Discovery & Registration

## Features
- Photo-rich home page and event discovery
- Search and category filters
- Event detail pages and registration forms
- SQLite registration storage and unique registration IDs
- Look up registrations using the student's email address
- Responsive layout for phones, tablets and desktops

## Run on macOS
```bash
cd EVENTORA
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

The sample event dates and event information are demonstration data. Update `EVENTS` in `app.py` for your college. Images load from Unsplash, so an internet connection is needed for the photos.

Before real deployment, change `app.secret_key`, add authentication/admin controls, validate and protect personal data, and use a production WSGI server instead of Flask debug mode.
