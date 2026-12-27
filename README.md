# Voice tutorials: call forwarding and a phone menu

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Node.js 20.12+](https://img.shields.io/badge/Node.js-20.12%2B-5FA04E.svg)](https://nodejs.org/)
[![Vobiz docs](https://img.shields.io/badge/Vobiz-docs-E83C00.svg)](https://www.vobiz.ai/docs/xml/overview/getting-started)

Answer calls to your Vobiz number with a small server: forward them to your phone, or play a menu that callers use by pressing keys. Each tutorial is in Python and Node.js.

**Built with:** VobizXML, Python with Flask, Node.js with Express

| Tutorial | Python | Node.js |
|---|---|---|
| [1. Forward calls to your phone](#1-forward-calls-to-your-phone) | `forward_calls.py` | `forward-calls.js` |
| [2. Build a phone menu (IVR)](#2-build-a-phone-menu-ivr) | `simple_ivr.py` | `simple-ivr.js` |

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz account with a phone number bought with paid funds. Trial numbers can't receive calls.
- A public HTTPS address for your server. Locally, use a tunnel such as [ngrok](https://ngrok.com).
- Two phones: one that rings, and one to call from.

> [!NOTE]
> When Vobiz rings the second phone, that's a separate outbound call, and it's billed as one.

## Set up

You do this once. Both tutorials use the same settings and the same application.

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-voice-tutorials.git
cd vobiz-voice-tutorials
```

### 2. Start a tunnel

In a second terminal:

```bash
ngrok http 3000
```

Copy the `https://` address it shows.

### 3. Configure

```bash
cp .env.example .env
```

Fill in `.env` with the values under [Configuration](#configuration).

### 4. Install the dependencies

Python:

```bash
cd python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Node.js:

```bash
cd node
npm install
```

Run the commands below from the same folder.

### 5. In the Vobiz console: point your number at the server

1. Go to **Voice** > **Applications** and click **Create XML Application**.
2. Set the **Answer URL** to `https://YOUR_TUNNEL/answer` and the **Hangup URL** to `https://YOUR_TUNNEL/hangup`, both with method `POST`. Save it.
3. Open the application. Under **Attached Numbers**, click **Attach** and pick your number.

## 1. Forward calls to your phone

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/forward-calls-dark.svg">
  <img src="./assets/forward-calls-light.svg" alt="A caller dials your Vobiz number, Vobiz asks your server what to do and rings your phone, you answer, and Vobiz connects you to the caller. If you don't answer, the caller can leave a voicemail.">
</picture>

Start the server.

Python:

```bash
python forward_calls.py
```

Node.js:

```bash
node forward-calls.js
```

**Test it.** Call your Vobiz number from the second phone:

1. Your phone rings and shows your Vobiz number. Answer it, and you're connected.
2. Call again and don't answer. After 20 seconds, the caller is asked to leave a message.
3. Leave a short message and press `#`. The server prints:

   ```text
   New voicemail: https://<recording address> 7 seconds
   ```

You need your Auth ID and Auth Token to download the recording.

## 2. Build a phone menu (IVR)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/simple-ivr-dark.svg">
  <img src="./assets/simple-ivr-light.svg" alt="The menu waits for one key. 1 connects the caller to sales, 2 plays the opening hours and returns to the menu, 9 repeats the menu, and no key ends the call.">
</picture>

Stop the first server with **Ctrl+C**, then start this one. You don't need to change anything in the console.

Python:

```bash
python simple_ivr.py
```

Node.js:

```bash
node simple-ivr.js
```

**Test it.** Call your Vobiz number and try each key:

| Key | What happens |
|---|---|
| `1` | The sales phone rings, and you're connected when it's answered |
| `2` | You hear the opening hours, then the menu again |
| `9` | The menu plays again |
| Any other key | You're asked to try again. The call ends after three wrong keys |
| No key | After 10 seconds you hear goodbye, and the call ends |

When a call ends, the server prints `Call ended` with the call UUID and the reason.

To change the menu, edit the text and the keys in `simple_ivr.py` or `simple-ivr.js`.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `PUBLIC_URL` | Yes | | Public HTTPS address of your server, without a path. |
| `VOBIZ_NUMBER` | Yes | | Your Vobiz number, with `+` and the country code. The phone that rings shows this number. |
| `FORWARD_TO` | For tutorial 1 | | The phone that rings when someone calls you. |
| `SALES_NUMBER` | For tutorial 2 | | The phone that rings when a caller presses 1. |
| `PORT` | No | `3000` | Port the server listens on. |

## Endpoints

| Method | Path | Used by | Description |
|---|---|---|---|
| POST | `/answer` | Both | The **Answer URL**. Returns what Vobiz should do with the call. |
| POST | `/dial-result` | Both | Runs when the call to the second phone ends or isn't answered. |
| POST | `/voicemail-ready` | Tutorial 1 | Receives the address of a new voicemail. |
| POST | `/menu-choice` | Tutorial 2 | Receives the key the caller pressed. |
| POST | `/hangup` | Both | The **Hangup URL**. Logs the end of the call. |

## Run the tests

The tests send both versions the same requests Vobiz sends during a call. They need no account and place no calls. From the main folder, with the Node.js packages installed:

```bash
pip install -r tests/requirements.txt
pytest
```

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Calls never reach your server | The number isn't attached to the application, or it's a trial number | Attach a number bought with paid funds. Check that it isn't linked to a SIP trunk. |
| The call drops as soon as it's answered | Vobiz can't reach your server | Check that ngrok is running and that the Answer URL in the console matches its address. |
| The second phone never rings | `VOBIZ_NUMBER` isn't a number on your account, or the other number is wrong | Correct them in `.env` and restart the server. |
| Your phone is busy when you test | You called from the same phone the call is forwarded to | Call from a different phone. |
| Your mobile operator's voicemail answers | It picks up before 20 seconds, so Vobiz sees the call as answered | Lower `timeout` in the `<Dial>` element, or turn off voicemail on your phone. |
| The menu says goodbye too soon | Callers need more time to choose | Raise `executionTimeout`, up to 60 seconds. |

## Before you go to production

- **Check that requests come from Vobiz.** The server accepts any request, and `/answer` shows the phone number you forward to. [Validate the callback signature](https://www.vobiz.ai/docs/concepts/validating-callbacks), or [allow only Vobiz IP addresses](https://www.vobiz.ai/docs/concepts/ip-whitelisting).
- **Use a fixed address.** Host the server somewhere permanent instead of using a tunnel.
- **Use a production web server** for Python, such as Gunicorn. These scripts run Flask's development server.
- **Protect voicemails.** They're personal data. Limit who can download them, and delete them when you no longer need them.

## Learn more

- [How VobizXML works](https://www.vobiz.ai/docs/xml/overview/how-it-works)
- [Dial: connect a call to another phone](https://www.vobiz.ai/docs/xml/dial)
- [Gather: collect key presses](https://www.vobiz.ai/docs/xml/gather)
- [Record a voicemail](https://www.vobiz.ai/docs/xml/record/record-a-voicemail)

## Support

- **A problem with this example:** [open an issue](https://github.com/vobiz-ai/vobiz-voice-tutorials/issues).
- **Your account, your numbers or a live call:** in the [Vobiz Console](https://console.vobiz.ai), click **Support** > **Submit a Ticket**. Include the call UUID and the time of the call. Never share your Auth Token.
- **Platform status:** [status.vobiz.ai](https://status.vobiz.ai)

## License

[MIT](./LICENSE) © Vobiz
