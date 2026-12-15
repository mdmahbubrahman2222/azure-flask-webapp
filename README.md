# Deploy a Web App to Azure App Service

Python Flask web application deployed to Microsoft Azure App Service (Linux, Python 3.12, Free F1).

## Routes
- `/` – homepage
- `/about` – project information
- `/health` – JSON health check

## Run locally
```
python -m venv .venv
.venv\Scripts\activate        # Windows  (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Azure startup command
```
gunicorn --bind=0.0.0.0 --timeout 600 app:app
```
