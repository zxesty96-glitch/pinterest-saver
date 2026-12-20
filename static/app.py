
import os
import json
import hmac
import hashlib
import time
from urllib.parse import parse_qsl, urlparse

from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv

from database import (
    save_user,
    add_download,
    get_history,
    get_statistics
)

load_dotenv()

app = Flask(__name__, static_folder="static")

BOT_TOKEN = os.getenv("BOT_TOKEN", "")


def verify_telegram(init_data):
    if not BOT_TOKEN or not init_data:
        return None

    try:
        data = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = data.pop("hash", None)

        if not received_hash:
            return None

        auth_date = int(data.get("auth_date", 0))

        if time.time() - auth_date > 86400:
            return None

        data_check_string = "\n".join(
            f"{key}={value}" for key, value in sorted(data.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            return None

        user = json.loads(data.get("user", "{}"))

        if not user.get("id"):
            return None

        return user

    except (ValueError, TypeError, json.JSONDecodeError):
        return None


def authenticated_user():
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    return verify_telegram(init_data)


def pinterest_url_is_valid(value):
    try:
        parsed = urlparse(value)
        host = (parsed.hostname or "").lower()

        return (
            parsed.scheme == "https"
            and (
                host == "pin.it"
                or host.endswith(".pinterest.com")
                or host == "pinterest.com"
            )
        )
    except ValueError:
        return False


@app.route("/")
def home():
    return send_from_directory("static", "index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status": "online",
        "service": "Pinterest Saver"
    })


@app.route("/api/me")
def me():
    user = authenticated_user()

    if not user:
        return jsonify({"error": "Telegram authentication failed"}), 401

    save_user(
        user["id"],
        user.get("username"),
        user.get("first_name")
    )

    return jsonify({
        "id": user["id"],
        "username": user.get("username"),
        "first_name": user.get("first_name")
    })


@app.route("/api/preview", methods=["POST"])
def preview():
    user = authenticated_user()

    if not user:
        return jsonify({"error": "Authentication required"}), 401

    body = request.get_json(silent=True) or {}
    url = body.get("url", "").strip()

    if not pinterest_url_is_valid(url):
        return jsonify({"error": "Invalid Pinterest URL"}), 400

    save_user(
        user["id"],
        user.get("username"),
        user.get("first_name")
    )

    download_id = add_download(user["id"], url)

    return jsonify({
        "success": True,
        "download_id": download_id,
        "message": "Pinterest link accepted. Media processing is not configured yet."
    })


@app.route("/api/history")
def history():
    user = authenticated_user()

    if not user:
        return jsonify({"error": "Authentication required"}), 401

    save_user(
        user["id"],
        user.get("username"),
        user.get("first_name")
    )

    return jsonify({
        "items": get_history(user["id"])
    })


@app.route("/api/stats")
def stats():
    user = authenticated_user()

    if not user or user["id"] != int(os.getenv("ADMIN_ID", "0")):
        return jsonify({"error": "Forbidden"}), 403

    return jsonify(get_statistics())


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
