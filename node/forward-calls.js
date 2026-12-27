// Forwards calls to your phone, and takes a voicemail if you don't answer.

import { createApp, phoneNumber, publicUrl, run, xml } from "./common.js";

const URL = publicUrl();
const VOBIZ_NUMBER = phoneNumber("VOBIZ_NUMBER");
const FORWARD_TO = phoneNumber("FORWARD_TO");
const app = createApp();

app.post("/answer", (req, res) => {
  // The caller ID must be a number on your account, so your phone shows your Vobiz number.
  xml(res, `
  <Dial callerId="${VOBIZ_NUMBER}" timeout="20" action="${URL}/dial-result" method="POST">
    <Number>${FORWARD_TO}</Number>
  </Dial>
`);
});

app.post("/dial-result", (req, res) => {
  if (req.body?.DialStatus === "completed") return xml(res);
  xml(res, `
  <Speak>Sorry, I can't take your call right now. Leave a message after the beep.</Speak>
  <Record maxLength="120" finishOnKey="#" redirect="false" callbackUrl="${URL}/voicemail-ready"/>
  <Speak>Thanks. Goodbye.</Speak>
`);
});

app.post("/voicemail-ready", (req, res) => {
  console.log("New voicemail:", req.body?.RecordUrl, req.body?.RecordingDuration, "seconds");
  res.sendStatus(200);
});

run(app);
