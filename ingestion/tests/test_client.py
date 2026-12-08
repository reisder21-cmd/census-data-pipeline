"""Tests for census_ingest.client, with the network and sleep replaced by fakes."""

import logging
from unittest.mock import Mock

import pytest
import requests

from census_ingest.client import CensusAPIError, fetch
from census_ingest.config import Settings

SAMPLE_ROWS = [["NAME", "state", "county"], ["Autauga County, Alabama", "01", "001"]]


# ---------- Plumbing: builds the fakes. No need to edit. ----------

def make_response(status_code, json_data=None, text=""):
    """A fake API reply."""
    response = Mock()
    response.status_code = status_code
    response.text = text
    if json_data is not None:
        response.json.return_value = json_data
    else:
        response.json.side_effect = ValueError("not JSON")
    return response


@pytest.fixture
def settings():
    return Settings(api_key="test-key-123", year=2024)


@pytest.fixture
def fake_sleep(monkeypatch):
    sleep = Mock()
    monkeypatch.setattr("census_ingest.client.time.sleep", sleep)
    return sleep


def patch_get(monkeypatch, *outcomes):
    """Each API call returns (or raises) the next outcome, in order."""
    fake_get = Mock(side_effect=list(outcomes))
    monkeypatch.setattr("census_ingest.client.requests.get", fake_get)
    return fake_get


# ---------- Example (complete): success on the first try ----------

def test_success_on_first_try(monkeypatch, settings, fake_sleep):
    fake_get = patch_get(monkeypatch, make_response(200, json_data=SAMPLE_ROWS))

    result = fetch(settings)

    assert result == SAMPLE_ROWS
    assert fake_get.call_count == 1
    fake_sleep.assert_not_called()


# ---------- 1. Retries: 503, 503, then success ----------

def test_retries_on_503_then_succeeds(monkeypatch, settings, fake_sleep):
    fake_get = patch_get(
        monkeypatch,
        make_response(503),
        make_response(503),
        make_response(200, json_data=SAMPLE_ROWS),
    )

    result = fetch(settings)

    assert result == SAMPLE_ROWS
    assert fake_get.call_count == 3
    assert fake_sleep.call_count == 2


# ---------- 2. A 400 stops immediately ----------

def test_400_fails_immediately(monkeypatch, settings, fake_sleep):
    fake_get = patch_get(monkeypatch, make_response(400, text="error: unknown variable"))

    with pytest.raises(CensusAPIError):
        fetch(settings)
    assert fake_get.call_count == 1
    fake_sleep.assert_not_called()


# ---------- 3. Security: the key never reaches the logs ----------

def test_api_key_never_logged(monkeypatch, settings, fake_sleep, caplog):
    caplog.set_level(logging.DEBUG)          # record every log message
    patch_get(
        monkeypatch,
        requests.ConnectionError("failed: ...?key=test-key-123"),   # an error that CONTAINS the key
        make_response(200, json_data=SAMPLE_ROWS),
    )

    fetch(settings)

    assert "test-key-123" not in caplog.text

    # TODO: "test-key-123" does not appear in caplog.text
    #       Hint: assert "..." not in caplog.text