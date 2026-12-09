"""The Nalo sender (#52), without the network: urlopen is replaced, so no text is sent and no key is needed."""

import io
import json

import pytest

from app import sms


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fake_urlopen(answer, seen):
    def urlopen(req, timeout):
        seen.append(json.loads(req.data))
        return FakeResponse(json.dumps(answer).encode())
    return urlopen


def test_numbers_become_msisdn():
    assert sms.to_msisdn("+233244000111") == "233244000111"
    assert sms.to_msisdn("0244000111") == "233244000111"


def test_send_posts_key_number_and_sender(monkeypatch):
    seen = []
    monkeypatch.setenv("NALO_SMS_API_KEY", "test-key")
    monkeypatch.setenv("NALO_SMS_SENDER_ID", "WSB")
    monkeypatch.setattr(sms.urllib.request, "urlopen", fake_urlopen({"status": "1701", "job_id": "j1"}, seen))
    assert sms.send("+233244000111", "Come now") == "j1"
    assert seen == [{"key": "test-key", "msisdn": "233244000111", "message": "Come now", "sender_id": "WSB"}]


def test_refusal_and_missing_key_raise(monkeypatch):
    monkeypatch.setenv("NALO_SMS_API_KEY", "test-key")
    monkeypatch.setattr(sms.urllib.request, "urlopen", fake_urlopen({"status": "1702"}, []))
    with pytest.raises(sms.SmsError, match="1702"):
        sms.send("+233244000111", "Come now")
    monkeypatch.delenv("NALO_SMS_API_KEY")
    with pytest.raises(sms.SmsError, match="not set"):
        sms.send("+233244000111", "Come now")
