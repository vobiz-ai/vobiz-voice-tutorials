# Vobiz voice tutorials

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Node.js 20.12+](https://img.shields.io/badge/Node.js-20.12%2B-5FA04E.svg)](https://nodejs.org/)
[![Vobiz docs](https://img.shields.io/badge/Vobiz-docs-E83C00.svg)](https://www.vobiz.ai/docs/xml/overview/getting-started)

Small, complete examples that answer calls to your Vobiz number. Each folder is one tutorial, in Python and Node.js, and works on its own.

| Tutorial | What you build | Code |
|---|---|---|
| [Call forwarding](./call-forwarding) | Calls to your Vobiz number ring your phone. If you don't answer, the caller leaves a voicemail | [Python](./call-forwarding/python/app.py) · [Node.js](./call-forwarding/node/app.js) |
| [Phone menu (IVR)](./ivr-menu) | Callers press a key to reach sales, hear your opening hours or repeat the menu | [Python](./ivr-menu/python/app.py) · [Node.js](./ivr-menu/node/app.js) |

**Built with:** VobizXML, Python with Flask, Node.js with Express

## Get started

```bash
git clone https://github.com/vobiz-ai/vobiz-voice-tutorials.git
cd vobiz-voice-tutorials
```

Open the folder of the tutorial you want and follow its README. You need a Vobiz account with a phone number bought with paid funds.

## How it works

1. Someone calls your Vobiz number.
2. Vobiz asks your server what to do.
3. Your server answers with VobizXML, such as `<Dial>` to ring a phone or `<Gather>` to wait for a key.
4. Vobiz does it, then asks your server for the next step.

[How VobizXML works](https://www.vobiz.ai/docs/xml/overview/how-it-works) explains this in more detail.

## Run the tests

The tests send both versions of each tutorial the same requests Vobiz sends during a call. They need no account and place no calls.

```bash
npm ci --prefix call-forwarding/node
npm ci --prefix ivr-menu/node
pip install -r tests/requirements.txt
pytest
```

## Support

- **A problem with an example:** [open an issue](https://github.com/vobiz-ai/vobiz-voice-tutorials/issues).
- **Your account, your numbers or a live call:** in the [Vobiz Console](https://console.vobiz.ai), click **Support** > **Submit a Ticket**. Include the call UUID and the time of the call. Never share your Auth Token.
- **Platform status:** [status.vobiz.ai](https://status.vobiz.ai)

## License

[MIT](./LICENSE) © Vobiz
