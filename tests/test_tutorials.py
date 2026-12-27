"""Runs the Python and Node.js servers and sends them the requests Vobiz sends during a call. No call is placed."""

import os
import socket
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).parent.parent
URL = "https://app.example.com"
VOBIZ, PHONE, SALES = "+15550000001", "+15550000002", "+15550000003"
COMMANDS = {
    "python": lambda tutorial: [sys.executable, str(ROOT / tutorial / "python" / "app.py")],
    "node": lambda tutorial: ["node", str(ROOT / tutorial / "node" / "app.js")],
}


def environment(**extra):
    settings = {"PUBLIC_URL": URL + "/", "VOBIZ_NUMBER": VOBIZ, "FORWARD_TO": PHONE, "SALES_NUMBER": SALES}
    return {**os.environ, **settings, **extra}


class Server:
    def __init__(self, language, tutorial):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.address = f"http://127.0.0.1:{port}"
        self.process = subprocess.Popen(COMMANDS[language](tutorial), env=environment(PORT=str(port)), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        for _ in range(100):
            try:
                requests.post(self.address + "/hangup", timeout=1)
                break
            except requests.ConnectionError:
                time.sleep(0.1)

    def post(self, path, **fields):
        """Send a callback and return the reply as a list of XML elements."""
        response = requests.post(self.address + path.removeprefix(URL), data=fields, timeout=5)
        assert response.status_code == 200
        assert response.headers["Content-Type"].startswith("application/xml")
        return list(ET.fromstring(response.content))

    def log(self, path, **fields):
        assert requests.post(self.address + path, data=fields, timeout=5).status_code == 200
        return self.stop()

    def stop(self):
        self.process.terminate()
        return self.process.communicate(timeout=10)[0]


@pytest.fixture(params=COMMANDS)
def language(request):
    return request.param


@pytest.fixture
def forward(language):
    server = Server(language, "call-forwarding")
    yield server
    server.process.kill()


@pytest.fixture
def ivr(language):
    server = Server(language, "ivr-menu")
    yield server
    server.process.kill()


def tags(elements):
    return [element.tag for element in elements]


def test_forwards_the_call(forward):
    (dial,) = forward.post("/answer")
    assert dial.attrib == {"callerId": VOBIZ, "timeout": "20", "action": f"{URL}/dial-result", "method": "POST"}
    assert dial.find("Number").text == PHONE


def test_nothing_more_after_an_answered_call(forward):
    assert forward.post("/dial-result", DialStatus="completed") == []


@pytest.mark.parametrize("status", ["no-answer", "busy", "failed", "cancel"])
def test_takes_a_voicemail(forward, status):
    elements = forward.post("/dial-result", DialStatus=status)
    assert tags(elements) == ["Speak", "Record", "Speak"]
    assert elements[1].get("callbackUrl") == f"{URL}/voicemail-ready"


def test_logs_the_voicemail(forward):
    output = forward.log("/voicemail-ready", RecordUrl="https://example.com/a.mp3", RecordingDuration="7")
    assert "New voicemail: https://example.com/a.mp3 7 seconds" in output
    assert f"Answer URL: {URL}/answer" in output


def test_menu(ivr):
    gather, goodbye = ivr.post("/answer")
    assert (gather.get("numDigits"), gather.get("inputType")) == ("1", "dtmf")
    assert gather.get("action") == f"{URL}/menu-choice?try=1"
    assert "Goodbye" in goodbye.text


def test_menu_choices(ivr):
    speak, dial = ivr.post("/menu-choice", Digits="1")
    assert (dial.get("callerId"), dial.find("Number").text) == (VOBIZ, SALES)
    speak, redirect = ivr.post("/menu-choice", Digits="2")
    assert "Monday to Friday" in speak.text and redirect.text == f"{URL}/answer"
    (redirect,) = ivr.post("/menu-choice", Digits="9")
    assert redirect.text == f"{URL}/answer"
    assert tags(ivr.post("/menu-choice", Digits="")) == ["Speak"]
    assert tags(ivr.post("/menu-choice")) == ["Speak"]


def test_three_wrong_keys_end_the_call(ivr):
    path, seen = "/answer", 0
    while path:
        gather = ivr.post(path)[0]
        elements = ivr.post(gather.get("action"), Digits="5")
        path = elements[1].text if len(elements) > 1 else None
        seen += 1
    assert seen == 3 and "Goodbye" in elements[0].text


def test_a_bad_try_value_is_ignored(ivr):
    assert ivr.post('/answer?try="><Hangup/>')[0].get("action").endswith("?try=1")


def test_sales_result(ivr):
    assert ivr.post("/dial-result", DialStatus="completed") == []
    assert "nobody from sales" in ivr.post("/dial-result", DialStatus="no-answer")[0].text


def test_logs_the_hangup(ivr):
    assert "Call ended: call-1 NORMAL_CLEARING" in ivr.log("/hangup", CallUUID="call-1", HangupCause="NORMAL_CLEARING")


@pytest.mark.parametrize("name, value", [("VOBIZ_NUMBER", "+91XXXXXXXXXX"), ("FORWARD_TO", ""), ("PUBLIC_URL", "http://localhost")])
def test_wrong_settings_are_explained(language, name, value):
    result = subprocess.run(COMMANDS[language]("call-forwarding"), env=environment(**{name: value}), capture_output=True, text=True, timeout=20)
    assert result.returncode == 1 and f"Set {name} in .env" in result.stderr
