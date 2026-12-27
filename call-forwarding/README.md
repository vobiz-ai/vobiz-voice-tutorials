# Forward calls to your phone

When someone calls your Vobiz number, your own phone rings. If you don't answer within 20 seconds, the caller can leave a voicemail.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/how-it-works-dark.svg">
  <img src="./assets/how-it-works-light.svg" alt="A caller dials your Vobiz number, Vobiz asks your server what to do and rings your phone, you answer, and Vobiz connects you to the caller. If you don't answer, the caller can leave a voicemail.">
</picture>

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz number bought with paid funds. Trial numbers can't receive calls.
- A public HTTPS address for your server. Locally, use a tunnel such as [ngrok](https://ngrok.com).
- Two phones: yours, and a second one to call from.

## Run it

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-voice-tutorials.git
cd vobiz-voice-tutorials/call-forwarding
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

Call your Vobiz number from the second phone:

1. Your phone rings and shows your Vobiz number. Answer it, and you're connected.
2. Call again and don't answer. After 20 seconds, the caller is asked to leave a message.
3. Leave a short message and press `#`. The server prints:

   ```text
   New voicemail: https://<recording address> 7 seconds
   ```

You need your Auth ID and Auth Token to download the recording.

> [!NOTE]
> The call to your phone is a separate outbound call, and it's billed as one.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `PUBLIC_URL` | Yes | | Public HTTPS address of your server, without a path. |
| `VOBIZ_NUMBER` | Yes | | Your Vobiz number, with `+` and the country code. The phone that rings shows this number. |
| `FORWARD_TO` | Yes | | The phone that rings when someone calls you. |
| `PORT` | No | `3000` | Port the server listens on. |

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/answer` | The **Answer URL**. Tells Vobiz what to do with the call. |
| POST | `/dial-result` | Runs when the call to your phone ends or isn't answered. Asks for a voicemail if you didn't answer. |
| POST | `/voicemail-ready` | Receives the address of a new voicemail. |
| POST | `/hangup` | The **Hangup URL**. Logs the end of the call. |

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Calls never reach your server | The number isn't attached to the application, or it's a trial number | Attach a number bought with paid funds. Check that it isn't linked to a SIP trunk. |
| The call drops as soon as it's answered | Vobiz can't reach your server | Check that ngrok is running and that the Answer URL in the console matches its address. |
| Your phone never rings | `VOBIZ_NUMBER` isn't a number on your account, or `FORWARD_TO` is wrong | Correct them in `.env` and restart the server. |
| Your phone is busy when you test | You called from the same phone the call is forwarded to | Call from a different phone. |
| Your mobile operator's voicemail answers | It picks up before 20 seconds, so Vobiz sees the call as answered | Lower `timeout` in the `<Dial>` element, or turn off voicemail on your phone. |

## Before you go to production

- **Check that requests come from Vobiz.** The server accepts any request, and its replies show the phone number you forward to. [Validate the callback signature](https://www.vobiz.ai/docs/concepts/validating-callbacks), or [allow only Vobiz IP addresses](https://www.vobiz.ai/docs/concepts/ip-whitelisting).
- **Use a fixed address.** Host the server somewhere permanent instead of using a tunnel.
- **Use a production web server** for Python, such as Gunicorn. `python app.py` runs Flask's development server.
- **Protect voicemails.** They're personal data. Limit who can download them, and delete them when you no longer need them.

## Learn more

- [Dial: connect a call to another phone](https://www.vobiz.ai/docs/xml/dial)
- [Record a voicemail](https://www.vobiz.ai/docs/xml/record/record-a-voicemail)
