"""Shared by the tutorials: settings, XML replies and the hangup route."""

import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, Response, request

load_dotenv(Path(__file__).parent.parent / ".env")


def phone_number(name):
    value = os.getenv(name, "")
    if not re.fullmatch(r"\+[1-9]\d{6,14}", value):
        sys.exit(f"Set {name} in .env to a full number with + and country code.")
    return value


def public_url():
    value = os.getenv("PUBLIC_URL", "").rstrip("/")
    if not value.startswith("https://"):
        sys.exit("Set PUBLIC_URL in .env to the https:// address of your server.")
    return value


def xml(body=""):
    document = f'<?xml version="1.0" encoding="UTF-8"?>\n<Response>{body}</Response>'
    return Response(document, mimetype="application/xml")


def create_app():
    app = Flask(__name__)

    @app.post("/hangup")
    def hangup():
        print("Call ended:", request.form.get("CallUUID"), request.form.get("HangupCause"), flush=True)
        return "", 200

    return app


def run(app):
    print(f"Answer URL: {public_url()}/answer")
    print(f"Hangup URL: {public_url()}/hangup", flush=True)
    app.run(port=int(os.getenv("PORT") or 3000))
