"""Answer calls with a phone menu: 1 for sales, 2 for opening hours, 9 to repeat."""

from flask import request

from common import create_app, phone_number, public_url, run, xml

URL = public_url()
VOBIZ_NUMBER = phone_number("VOBIZ_NUMBER")
SALES_NUMBER = phone_number("SALES_NUMBER")
MAX_TRIES = 3
app = create_app()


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


if __name__ == "__main__":
    run(app)
