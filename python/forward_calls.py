"""Forward calls to your phone, and take a voicemail if you don't answer."""

from flask import request

from common import create_app, phone_number, public_url, run, xml

URL = public_url()
VOBIZ_NUMBER = phone_number("VOBIZ_NUMBER")
FORWARD_TO = phone_number("FORWARD_TO")
app = create_app()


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


if __name__ == "__main__":
    run(app)
