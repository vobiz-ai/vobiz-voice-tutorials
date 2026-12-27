"""Answer calls with a phone menu: 1 for sales, 2 for opening hours, 9 to repeat."""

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
SALES_NUMBER = phone_number("SALES_NUMBER")
MAX_TRIES = 3
app = Flask(__name__)


def xml(body=""):
    document = f'<?xml version="1.0" encoding="UTF-8"?>\n<Response>{body}</Response>'
    return Response(document, mimetype="application/xml")


def current_try():
    return request.args.get("try", 1, type=int)


@app.post("/answer")
def answer():
    return xml(f"""
  <Gather action="{URL}/menu-choice?try={current_try()}" method="POST" inputType="dtmf" numDigits="1" executionTimeout="10">
    <Speak>Thanks for calling. Press 1 for sales, 2 for our opening hours, or 9 to hear this again.</Speak>
  </Gather>
  <Speak>We didn't get your choice. Goodbye.</Speak>
""")


@app.post("/menu-choice")
def menu_choice():
    digit = request.form.get("Digits", "")
    if digit == "1":
        # The caller ID must be a number on your account, so sales sees your Vobiz number.
        return xml(f"""
  <Speak>Connecting you to sales.</Speak>
  <Dial callerId="{VOBIZ_NUMBER}" timeout="30" action="{URL}/dial-result" method="POST">
    <Number>{SALES_NUMBER}</Number>
  </Dial>
""")
    if digit == "2":
        return xml(f"""
  <Speak>We're open Monday to Friday, 9 AM to 6 PM.</Speak>
  <Redirect>{URL}/answer</Redirect>
""")
    if digit == "9":
        return xml(f"<Redirect>{URL}/answer</Redirect>")
    if digit == "" or current_try() >= MAX_TRIES:
        return xml("<Speak>Sorry, we couldn't get your choice. Goodbye.</Speak>")
    return xml(f"""
  <Speak>Sorry, that's not an option.</Speak>
  <Redirect>{URL}/answer?try={current_try() + 1}</Redirect>
""")


@app.post("/dial-result")
def dial_result():
    if request.form.get("DialStatus") == "completed":
        return xml()
    return xml("<Speak>Sorry, nobody from sales is free right now. Please call back later. Goodbye.</Speak>")


@app.post("/hangup")
def hangup():
    print("Call ended:", request.form.get("CallUUID"), request.form.get("HangupCause"), flush=True)
    return "", 200


if __name__ == "__main__":
    print(f"Answer URL: {URL}/answer")
    print(f"Hangup URL: {URL}/hangup", flush=True)
    app.run(port=int(os.getenv("PORT") or 3000))
