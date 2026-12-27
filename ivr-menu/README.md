# Build a phone menu (IVR)

Callers hear a menu and press a key: 1 for sales, 2 for your opening hours, or 9 to hear it again. IVR stands for interactive voice response.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/how-it-works-dark.svg">
  <img src="./assets/how-it-works-light.svg" alt="The menu waits for one key. 1 connects the caller to sales, 2 plays the opening hours and returns to the menu, 9 repeats the menu, and no key ends the call.">
</picture>

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz number bought with paid funds. Trial numbers can't receive calls.
- A public HTTPS address for your server. Locally, use a tunnel such as [ngrok](https://ngrok.com).
- Two phones: one that rings for sales, and one to call from.

## Run it

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-voice-tutorials.git
cd vobiz-voice-tutorials/ivr-menu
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

### 4. Start the server

Python:

```bash
cd python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Node.js:

```bash
cd node
npm install
npm start
```

The server prints its **Answer URL** and **Hangup URL**.

### 5. In the Vobiz console: point your number at the server

1. Go to **Voice** > **Applications** and click **Create XML Application**.
2. Paste the printed **Answer URL** and **Hangup URL**, both with method `POST`, and save.
3. Open the application. Under **Attached Numbers**, click **Attach** and pick your number.

### 6. Test it

Call your Vobiz number and try each key:

| Key | What happens |
|---|---|
| `1` | The sales phone rings, and you're connected when it's answered |
| `2` | You hear the opening hours, then the menu again |
| `9` | The menu plays again |
| Any other key | You're asked to try again. The call ends after three wrong keys |
| No key | After 10 seconds you hear goodbye, and the call ends |

When a call ends, the server prints `Call ended` with the call UUID and the reason.

> [!NOTE]
> The call to the sales phone is a separate outbound call, and it's billed as one.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `PUBLIC_URL` | Yes | | Public HTTPS address of your server, without a path. |
| `VOBIZ_NUMBER` | Yes | | Your Vobiz number, with `+` and the country code. The phone that rings shows this number. |
| `SALES_NUMBER` | Yes | | The phone that rings when a caller presses 1. |
| `PORT` | No | `3000` | Port the server listens on. |

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/answer` | The **Answer URL**. Tells Vobiz what to do with the call. |
| POST | `/menu-choice` | Receives the key the caller pressed. |
| POST | `/dial-result` | Runs when the call to sales ends or isn't answered. |
| POST | `/hangup` | The **Hangup URL**. Logs the end of the call. |

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Calls never reach your server | The number isn't attached to the application, or it's a trial number | Attach a number bought with paid funds. Check that it isn't linked to a SIP trunk. |
| The call drops as soon as it's answered | Vobiz can't reach your server | Check that ngrok is running and that the Answer URL in the console matches its address. |
| Pressing 1 says nobody is free straight away | `VOBIZ_NUMBER` isn't a number on your account, or `SALES_NUMBER` is wrong | Correct them in `.env` and restart the server. |
| The menu says goodbye too soon | Callers need more time to choose | Raise `executionTimeout` in the `<Gather>` element, up to 60 seconds. |

## Before you go to production

- **Check that requests come from Vobiz.** The server accepts any request, and its replies show your sales number. [Validate the callback signature](https://www.vobiz.ai/docs/concepts/validating-callbacks), or [allow only Vobiz IP addresses](https://www.vobiz.ai/docs/concepts/ip-whitelisting).
- **Use a fixed address.** Host the server somewhere permanent instead of using a tunnel.
- **Use a production web server** for Python, such as Gunicorn. `python app.py` runs Flask's development server.

## Make it your own

To change the menu, edit the `<Speak>` text in `/answer` and the keys in `/menu-choice`.

## Learn more

- [Gather: collect key presses](https://www.vobiz.ai/docs/xml/gather)
- [Dial: connect a call to another phone](https://www.vobiz.ai/docs/xml/dial)
