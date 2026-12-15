import logging
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template_string
from markupsafe import Markup

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("azure-flask-webapp")

app = Flask(__name__)

# Page bodies are fixed HTML written in this file and marked safe with Markup().
# No request data is ever placed in them, and any plain string passed as a
# template value (such as the title) is escaped by Jinja automatically.
PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ title }}</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 0; background: #f3f6fb; color: #1b2430; }
    header { background: #0078d4; color: #fff; padding: 24px 40px; }
    nav a { color: #fff; margin-right: 18px; text-decoration: none; font-weight: bold; }
    main { max-width: 760px; margin: 32px auto; background: #fff; padding: 28px 36px;
           border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
    footer { text-align: center; color: #667; font-size: 13px; padding: 16px; }
  </style>
</head>
<body>
  <header>
    <nav><a href="/">Home</a><a href="/about">About</a><a href="/health">Health</a></nav>
  </header>
  <main>{{ body }}</main>
  <footer>Woosong University &middot; Python Flask on Azure App Service</footer>
</body>
</html>"""


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'"
    return response


@app.route("/")
def home():
    body = Markup(
        "<h1>Welcome to My Azure Web App</h1>"
        "<p>This Python Flask application is deployed on Microsoft Azure App Service "
        "and served in production by Gunicorn.</p>"
    )
    return render_template_string(PAGE, title="Azure Flask Web App", body=body)


@app.route("/about")
def about():
    body = Markup(
        "<h2>About this project</h2>"
        "<p><b>Project:</b> Deploy a Web App to Azure App Service</p>"
        "<p><b>Student:</b> Rahman Md Mahbub (202412264)</p>"
        "<p><b>University:</b> Woosong University</p>"
        "<p><b>Stack:</b> Python, Flask, Gunicorn, GitHub, Azure App Service (Linux, Free F1)</p>"
    )
    return render_template_string(PAGE, title="About", body=body)


@app.route("/health")
def health():
    return jsonify(status="ok", time_utc=datetime.now(timezone.utc).isoformat())


@app.errorhandler(404)
def not_found(error):
    body = Markup("<h2>404 - Page not found</h2><p><a href='/'>Return to the homepage</a></p>")
    return render_template_string(PAGE, title="Not found", body=body), 404


@app.errorhandler(500)
def server_error(error):
    logger.exception("Unhandled server error: %s", error)
    body = Markup("<h2>500 - Something went wrong</h2><p>Please try again later.</p>")
    return render_template_string(PAGE, title="Server error", body=body), 500


if __name__ == "__main__":
    app.run()
