// Shared by the tutorials: settings, XML replies and the hangup route.

import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import express from "express";

const envFile = fileURLToPath(new URL("../.env", import.meta.url));
if (existsSync(envFile)) process.loadEnvFile(envFile);

function exit(message) {
  console.error(message);
  process.exit(1);
}

export function phoneNumber(name) {
  const value = process.env[name] ?? "";
  if (!/^\+[1-9]\d{6,14}$/.test(value)) exit(`Set ${name} in .env to a full number with + and country code.`);
  return value;
}

export function publicUrl() {
  const value = (process.env.PUBLIC_URL ?? "").replace(/\/+$/, "");
  if (!value.startsWith("https://")) exit("Set PUBLIC_URL in .env to the https:// address of your server.");
  return value;
}

export function xml(res, body = "") {
  res.type("application/xml").send(`<?xml version="1.0" encoding="UTF-8"?>\n<Response>${body}</Response>`);
}

export function createApp() {
  const app = express();
  app.use(express.urlencoded({ extended: false }));
  app.post("/hangup", (req, res) => {
    console.log("Call ended:", req.body?.CallUUID, req.body?.HangupCause);
    res.sendStatus(200);
  });
  return app;
}

export function run(app) {
  app.listen(process.env.PORT || 3000, (error) => {
    if (error) exit(`Couldn't start the server: ${error.message}`);
    console.log(`Answer URL: ${publicUrl()}/answer`);
    console.log(`Hangup URL: ${publicUrl()}/hangup`);
  });
}
