import logging

import pytest

from app import app

# Expected values must match add_security_headers() in app.py.
EXPECTED_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'",
}


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Welcome to My Azure Web App" in response.data


def test_about_page(client):
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About this project" in response.data
    assert b"Rahman Md Mahbub (202412264)" in response.data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_unknown_page_returns_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert b"Page not found" in response.data


@pytest.mark.parametrize("header, expected", EXPECTED_SECURITY_HEADERS.items())
def test_security_header(client, header, expected):
    response = client.get("/")
    assert header in response.headers, f"missing security header: {header}"
    assert response.headers[header] == expected


def test_security_headers_on_error_pages(client):
    response = client.get("/does-not-exist")
    for header, expected in EXPECTED_SECURITY_HEADERS.items():
        assert response.headers.get(header) == expected


def test_server_error_page(monkeypatch, caplog):
    """Trigger a real unhandled exception through the test client."""
    secret_detail = "database password is hunter2"

    def failing_view():
        raise RuntimeError(secret_detail)

    # In testing mode Flask re-raises exceptions instead of calling the 500
    # handler, so switch to production behaviour for this test only.
    monkeypatch.setitem(app.config, "TESTING", False)
    monkeypatch.setitem(app.config, "PROPAGATE_EXCEPTIONS", False)
    monkeypatch.setitem(app.view_functions, "about", failing_view)

    with caplog.at_level(logging.ERROR):
        with app.test_client() as client:
            response = client.get("/about")

    assert response.status_code == 500
    assert b"500 - Something went wrong" in response.data
    # No internal details reach the user...
    assert secret_detail.encode() not in response.data
    assert b"RuntimeError" not in response.data
    assert b"Traceback" not in response.data
    # ...but the error is logged for the operator.
    assert secret_detail in caplog.text
    # The 500 page also carries the security headers.
    for header, expected in EXPECTED_SECURITY_HEADERS.items():
        assert response.headers.get(header) == expected
