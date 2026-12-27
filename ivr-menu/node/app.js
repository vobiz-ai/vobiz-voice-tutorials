// Answers calls with a phone menu: 1 for sales, 2 for opening hours, 9 to repeat.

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
const SALES_NUMBER = phoneNumber("SALES_NUMBER");
const MAX_TRIES = 3;

const app = express();
app.use(express.urlencoded({ extended: false }));

function xml(res, body = "") {
  res.type("application/xml").send(`<?xml version="1.0" encoding="UTF-8"?>\n<Response>${body}</Response>`);
}

const currentTry = (req) => Number.parseInt(req.query.try, 10) || 1;

app.post("/answer", (req, res) => {
  xml(res, `
  <Gather action="${SERVER}/menu-choice?try=${currentTry(req)}" method="POST" inputType="dtmf" numDigits="1" executionTimeout="10">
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
  <Dial callerId="${VOBIZ_NUMBER}" timeout="30" action="${SERVER}/dial-result" method="POST">
    <Number>${SALES_NUMBER}</Number>
  </Dial>
`);
  }
  if (digit === "2") {
    return xml(res, `
  <Speak>We're open Monday to Friday, 9 AM to 6 PM.</Speak>
  <Redirect>${SERVER}/answer</Redirect>
`);
  }
  if (digit === "9") return xml(res, `<Redirect>${SERVER}/answer</Redirect>`);
  if (digit === "" || currentTry(req) >= MAX_TRIES) {
    return xml(res, "<Speak>Sorry, we couldn't get your choice. Goodbye.</Speak>");
  }
  xml(res, `
  <Speak>Sorry, that's not an option.</Speak>
  <Redirect>${SERVER}/answer?try=${currentTry(req) + 1}</Redirect>
`);
});

app.post("/dial-result", (req, res) => {
  if (req.body?.DialStatus === "completed") return xml(res);
  xml(res, "<Speak>Sorry, nobody from sales is free right now. Please call back later. Goodbye.</Speak>");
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
