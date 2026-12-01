"""Минимальный сервис коротких ссылок.

POST /shorten  {"url": "https://example.com"}  -> {"code": "abc123", "short_url": "..."}
GET  /<code>                                    -> 302 redirect на исходный URL
GET  /health                                    -> 200, когда приложение готово
"""

import json
import os
import secrets
import threading
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, request

DATA_FILE = os.environ.get("DATA_FILE", "/data/links.json")
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080")

app = Flask(__name__)
_lock = threading.Lock()


def _load() -> dict:
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save(data: dict) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, DATA_FILE)


def _is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


@app.get("/health")
def health():
    # Приложение готово: хранилище читается и записывается.
    try:
        data = _load()
        _save(data)
    except OSError:
        return jsonify({"status": "error"}), 500
    return jsonify({"status": "ok"}), 200


@app.post("/shorten")
def shorten():
    payload = request.get_json(silent=True) or {}
    url = payload.get("url", "")
    if not _is_valid_url(url):
        return jsonify({"error": "url должен начинаться с http:// или https://"}), 400
    code = secrets.token_urlsafe(4)[:6]
    with _lock:
        data = _load()
        data[code] = url
        _save(data)
    return jsonify({"code": code, "short_url": f"{BASE_URL}/{code}"}), 201


@app.get("/<code>")
def follow(code: str):
    url = _load().get(code)
    if url is None:
        return jsonify({"error": "not found"}), 404
    return redirect(url, code=302)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
