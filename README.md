# Deploy a Web App to Azure App Service

Python Flask web application deployed to Microsoft Azure App Service (Linux, Python 3.12, Free F1, East Asia).

- **Student:** Rahman Md Mahbub (202412264)
- **University:** Woosong University

## Routes
- `/` – homepage
- `/about` – project information
- `/health` – JSON health check (also used as the App Service Health check path)
- any other path – custom 404 page; unhandled errors return a generic 500 page and are logged

## Project files
- `app.py` – Flask application, error handlers and security headers
- `gunicorn.conf.py` – production server settings (2 workers × 4 threads)
- `requirements.txt` – runtime dependencies
- `requirements-dev.txt` – test dependencies
- `tests/test_app.py` – pytest tests for every route, all five security headers, and the 404 and 500 error pages
- `.github/workflows/main_mahbub-flask-webapp.yml` – GitHub Actions test-and-deploy workflow

## Run locally
```
python -m venv .venv
.venv\Scripts\activate        # Windows  (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
python app.py
```
Open http://127.0.0.1:5000

## Deployment
Every push to the `main` branch runs the GitHub Actions workflow:

1. **build** – installs `requirements.txt` and `requirements-dev.txt`, then runs `pytest`. If any test fails, the workflow stops and nothing is deployed.
2. **deploy** – signs in to Azure with OpenID Connect and a user-assigned managed identity (no password is stored in GitHub; the IDs are kept in repository secrets) and deploys with `azure/webapps-deploy`. App Service then installs the packages (`SCM_DO_BUILD_DURING_DEPLOYMENT=true`) and restarts the app.

Before the workflow was set up, the app was deployed manually from Azure Cloud Shell with `az webapp deploy --type zip`.

Azure startup command:
```
gunicorn --config gunicorn.conf.py app:app
```

## Measured performance
These figures come from tests run during the project. They measure different things:

| Measure | What it is | Result |
|---|---|---|
| Browser response time | Client-side: `fetch()` timing in Chrome in Korea; reuses connections over HTTP/2 | median about 95–103 ms for single requests; 155 ms median with 20 concurrent requests |
| Cloud Shell response time | Client-side: `curl` from Azure Cloud Shell (Southeast Asia); opens a new HTTPS connection for every request | median about 172–178 ms for single requests; about 920–945 ms with 20 concurrent requests |
| Azure Monitor `HttpResponseTime` | Platform metric recorded by App Service, measured at the platform, not at the client | average about 13 ms in the busiest test minute |
| Application Insights server response time | Application telemetry metric | average about 2.7 ms |

All 1,080 test requests succeeded. Because the Free F1 tier unloads idle apps, the first requests after a restart were slow: Azure Monitor recorded a maximum of about 64 seconds in the minute the app restarted.
