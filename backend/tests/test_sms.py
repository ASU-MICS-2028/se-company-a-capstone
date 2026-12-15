"""The gateway sender, without the network: urlopen is replaced, so no text is sent and no secret is needed."""

import io
import json
import urllib.error

import pytest

from app import sms


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fake_urlopen(answer, seen, status=200):
    def urlopen(req, timeout):
        seen.append((req.full_url, req.get_header("X-app-secret"), json.loads(req.data)))
        body = json.dumps(answer).encode()
        if status != 200:
            raise urllib.error.HTTPError(req.full_url, status, "error", {}, io.BytesIO(body))
        return FakeResponse(body)
    return urlopen


@pytest.fixture
def gateway_env(monkeypatch):
    monkeypatch.setenv("USSD_GATEWAY_APP_ID", "app1")
    monkeypatch.setenv("USSD_GATEWAY_SECRET", "test-secret")


def test_numbers_become_local():
    assert sms.to_local("+233244000111") == "0244000111"
    assert sms.to_local("233244000111") == "0244000111"
    assert sms.to_local("0244000111") == "0244000111"


def test_send_posts_number_and_message_with_the_secret(gateway_env, monkeypatch):
    seen = []
    answer = {"sent": True, "job_id": "j1", "remaining_today": 49}
    monkeypatch.setattr(sms.urllib.request, "urlopen", fake_urlopen(answer, seen))
    assert sms.send("+233244000111", "Come now") == "j1"
    assert seen == [("https://kit.mesorablocks.online/api/apps/app1/sms", "test-secret",
                     {"to": "0244000111", "message": "Come now"})]


@pytest.mark.parametrize("status", [403, 422, 429, 502])
def test_a_refusal_raises(gateway_env, monkeypatch, status):
    monkeypatch.setattr(sms.urllib.request, "urlopen", fake_urlopen({"detail": "no"}, [], status))
    with pytest.raises(sms.SmsError, match=f"HTTP {status}"):
        sms.send("+233244000111", "Come now")


def test_missing_settings_raise(monkeypatch):
    monkeypatch.delenv("USSD_GATEWAY_APP_ID", raising=False)
    monkeypatch.setenv("USSD_GATEWAY_SECRET", "test-secret")
    with pytest.raises(sms.SmsError, match="not set"):
        sms.send("+233244000111", "Come now")


def test_an_error_that_echoes_the_number_does_not_keep_it(gateway_env, monkeypatch):
    answer = {"detail": "not a Ghana number: 0244000111"}
    monkeypatch.setattr(sms.urllib.request, "urlopen", fake_urlopen(answer, [], 422))
    with pytest.raises(sms.SmsError) as e:
        sms.send("+233244000111", "Come now")
    assert "244000111" not in str(e.value)
