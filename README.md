# Deploy a Web App to Azure App Service

Python Flask web application deployed to Microsoft Azure App Service (Linux, Python 3.12, Free F1).

## Routes
- `/` – homepage
- `/about` – project information
- `/health` – JSON health check (also used as the App Service Health check path)
- any other path – custom 404 page; unhandled errors return a logged 500 page

## Project files
- `app.py` – Flask application, error handlers and security headers
- `gunicorn.conf.py` – production server settings (2 workers × 4 threads)
- `requirements.txt` – runtime dependencies
- `requirements-dev.txt` – test dependencies
- `tests/test_app.py` – pytest tests for every route

## Run locally
```
python -m venv .venv
.venv\Scripts\activate        # Windows  (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
python app.py
```
Open http://127.0.0.1:5000

## Azure startup command
```
gunicorn --config gunicorn.conf.py app:app
```
