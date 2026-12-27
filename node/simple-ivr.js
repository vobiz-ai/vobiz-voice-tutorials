// Answers calls with a phone menu: 1 for sales, 2 for opening hours, 9 to repeat.

import { createApp, phoneNumber, publicUrl, run, xml } from "./common.js";

const URL = publicUrl();
const VOBIZ_NUMBER = phoneNumber("VOBIZ_NUMBER");
const SALES_NUMBER = phoneNumber("SALES_NUMBER");
const MAX_TRIES = 3;
const app = createApp();

const currentTry = (req) => Number.parseInt(req.query.try, 10) || 1;

app.post("/answer", (req, res) => {
  xml(res, `
  <Gather action="${URL}/menu-choice?try=${currentTry(req)}" method="POST" inputType="dtmf" numDigits="1" executionTimeout="10">
    <Speak>Thanks for calling. Press 1 for sales, 2 for our opening hours, or 9 to hear this again.</Speak>
  </Gather>
  <Speak>We didn't get your choice. Goodbye.</Speak>
`);
});

app.post("/menu-choice", (req, res) => {
  const digit = req.body?.Digits ?? "";
  if (digit === "1") {
    // The caller ID must be a number on your account, so sales sees your Vobiz number.
    return xml(res, `
  <Speak>Connecting you to sales.</Speak>
  <Dial callerId="${VOBIZ_NUMBER}" timeout="30" action="${URL}/dial-result" method="POST">
    <Number>${SALES_NUMBER}</Number>
  </Dial>
`);
  }
  if (digit === "2") {
    return xml(res, `
  <Speak>We're open Monday to Friday, 9 AM to 6 PM.</Speak>
  <Redirect>${URL}/answer</Redirect>
`);
  }
  if (digit === "9") return xml(res, `<Redirect>${URL}/answer</Redirect>`);
  if (digit === "" || currentTry(req) >= MAX_TRIES) {
    return xml(res, "<Speak>Sorry, we couldn't get your choice. Goodbye.</Speak>");
  }
  xml(res, `
  <Speak>Sorry, that's not an option.</Speak>
  <Redirect>${URL}/answer?try=${currentTry(req) + 1}</Redirect>
`);
});

app.post("/dial-result", (req, res) => {
  if (req.body?.DialStatus === "completed") return xml(res);
  xml(res, "<Speak>Sorry, nobody from sales is free right now. Please call back later. Goodbye.</Speak>");
});

run(app);
