import importlib
import pytest
from fastapi.testclient import TestClient
import app.main as main_module


def _reload_app_with_origins(monkeypatch, origins_value):
    if origins_value is None:
        monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    else:
        monkeypatch.setenv("ALLOWED_ORIGINS", origins_value)
    reloaded = importlib.reload(main_module)
    return reloaded


def test_cors_unset_uses_localhost_defaults(monkeypatch):
    mod = _reload_app_with_origins(monkeypatch, None)
    assert mod.ALLOWED_ORIGINS == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    assert "*" not in mod.ALLOWED_ORIGINS

    client = TestClient(mod.app)
    resp = client.get("/api/v1/health", headers={"Origin": "http://localhost:5173"})
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_cors_comma_separated_merge_dedup_and_no_wildcard(monkeypatch):
    mod = _reload_app_with_origins(
        monkeypatch,
        " https://phantom-guard.vercel.app , http://localhost:5173 , * , https://preview.vercel.app ",
    )
    assert mod.ALLOWED_ORIGINS == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "https://phantom-guard.vercel.app",
        "https://preview.vercel.app",
    ]
    assert "*" not in mod.ALLOWED_ORIGINS
    assert len(mod.ALLOWED_ORIGINS) == len(set(mod.ALLOWED_ORIGINS))

    client = TestClient(mod.app)

    # Allowed production origin receives CORS headers
    allowed_resp = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://phantom-guard.vercel.app",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed_resp.status_code == 200
    assert allowed_resp.headers.get("access-control-allow-origin") == "https://phantom-guard.vercel.app"
    assert allowed_resp.headers.get("access-control-allow-credentials") == "true"

    # Unlisted origin is not allowed
    unlisted_resp = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://evil.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" not in unlisted_resp.headers
