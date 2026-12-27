// Forwards calls to your phone, and takes a voicemail if you don't answer.

import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import express from "express";

const envFile = fileURLToPath(new URL("../.env", import.meta.url));
if (existsSync(envFile)) process.loadEnvFile(envFile);

function exit(message) {
  console.error(message);
  process.exit(1);
}

function phoneNumber(name) {
  const value = process.env[name] ?? "";
  if (!/^\+[1-9]\d{6,14}$/.test(value)) exit(`Set ${name} in .env to a full number with + and country code.`);
  return value;
}

const SERVER = (process.env.PUBLIC_URL ?? "").replace(/\/+$/, "");
if (!SERVER.startsWith("https://")) exit("Set PUBLIC_URL in .env to the https:// address of your server.");
const VOBIZ_NUMBER = phoneNumber("VOBIZ_NUMBER");
const FORWARD_TO = phoneNumber("FORWARD_TO");

const app = express();
app.use(express.urlencoded({ extended: false }));

function xml(res, body = "") {
  res.type("application/xml").send(`<?xml version="1.0" encoding="UTF-8"?>\n<Response>${body}</Response>`);
}

app.post("/answer", (req, res) => {
  // The caller ID must be a number on your account, so your phone shows your Vobiz number.
  xml(res, `
  <Dial callerId="${VOBIZ_NUMBER}" timeout="20" action="${SERVER}/dial-result" method="POST">
    <Number>${FORWARD_TO}</Number>
  </Dial>
`);
});

app.post("/dial-result", (req, res) => {
  if (req.body?.DialStatus === "completed") return xml(res);
  xml(res, `
  <Speak>Sorry, I can't take your call right now. Leave a message after the beep.</Speak>
  <Record maxLength="120" finishOnKey="#" redirect="false" callbackUrl="${SERVER}/voicemail-ready"/>
  <Speak>Thanks. Goodbye.</Speak>
`);
});

app.post("/voicemail-ready", (req, res) => {
  console.log("New voicemail:", req.body?.RecordUrl, req.body?.RecordingDuration, "seconds");
  res.sendStatus(200);
});

app.post("/hangup", (req, res) => {
  console.log("Call ended:", req.body?.CallUUID, req.body?.HangupCause);
  res.sendStatus(200);
});

app.listen(process.env.PORT || 3000, (error) => {
  if (error) exit(`Couldn't start the server: ${error.message}`);
  console.log(`Answer URL: ${SERVER}/answer`);
  console.log(`Hangup URL: ${SERVER}/hangup`);
});
