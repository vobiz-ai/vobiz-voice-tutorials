"""Forward calls to your phone, and take a voicemail if you don't answer."""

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


URL = os.getenv("PUBLIC_URL", "").rstrip("/")
if not URL.startswith("https://"):
    sys.exit("Set PUBLIC_URL in .env to the https:// address of your server.")
VOBIZ_NUMBER = phone_number("VOBIZ_NUMBER")
FORWARD_TO = phone_number("FORWARD_TO")
app = Flask(__name__)


def xml(body=""):
    document = f'<?xml version="1.0" encoding="UTF-8"?>\n<Response>{body}</Response>'
    return Response(document, mimetype="application/xml")


@app.post("/answer")
def answer():
    # The caller ID must be a number on your account, so your phone shows your Vobiz number.
    return xml(f"""
  <Dial callerId="{VOBIZ_NUMBER}" timeout="20" action="{URL}/dial-result" method="POST">
    <Number>{FORWARD_TO}</Number>
  </Dial>
""")


@app.post("/dial-result")
def dial_result():
    if request.form.get("DialStatus") == "completed":
        return xml()
    return xml(f"""
  <Speak>Sorry, I can't take your call right now. Leave a message after the beep.</Speak>
  <Record maxLength="120" finishOnKey="#" redirect="false" callbackUrl="{URL}/voicemail-ready"/>
  <Speak>Thanks. Goodbye.</Speak>
""")


@app.post("/voicemail-ready")
def voicemail_ready():
    print("New voicemail:", request.form.get("RecordUrl"), request.form.get("RecordingDuration"), "seconds", flush=True)
    return "", 200


@app.post("/hangup")
def hangup():
    print("Call ended:", request.form.get("CallUUID"), request.form.get("HangupCause"), flush=True)
    return "", 200


if __name__ == "__main__":
    print(f"Answer URL: {URL}/answer")
    print(f"Hangup URL: {URL}/hangup", flush=True)
    app.run(port=int(os.getenv("PORT") or 3000))
