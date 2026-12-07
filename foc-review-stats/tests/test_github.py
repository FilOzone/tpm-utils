"""Unit tests for GraphQL error handling."""

from unittest import mock

import pytest

from foc_review_stats import github


def _session(*payloads):
    responses = []
    for payload in payloads:
        resp = mock.Mock(status_code=200)
        resp.json.return_value = payload
        responses.append(resp)
    http = mock.Mock()
    http.post.side_effect = responses
    session = mock.Mock()
    session.session.return_value = http
    return session, http


NOT_FOUND = {"type": "NOT_FOUND", "path": ["u_pullfrog"], "message": "not found"}
TRANSIENT = {"type": "SERVICE_UNAVAILABLE", "path": ["u_a"], "message": "try again"}


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr(github.time, "sleep", lambda _s: None)


def test_allow_not_found_returns_partial_data():
    data = {"u_a": {"login": "a", "name": "A"}, "u_pullfrog": None}
    session, http = _session({"data": data, "errors": [NOT_FOUND]})
    assert github.graphql(session, "q", allow_not_found=True) == data
    assert http.post.call_count == 1


def test_allow_not_found_still_retries_other_errors():
    bad = {"data": {"u_a": None}, "errors": [TRANSIENT]}
    good = {"data": {"u_a": {"login": "a", "name": "A"}}}
    session, http = _session(bad, good)
    assert github.graphql(session, "q", allow_not_found=True) == good["data"]
    assert http.post.call_count == 2


def test_allow_not_found_raises_on_null_data():
    payload = {"data": None, "errors": [NOT_FOUND]}
    session, _ = _session(payload, payload, payload)
    with pytest.raises(RuntimeError):
        github.graphql(session, "q", allow_not_found=True)


def test_default_raises_on_not_found():
    payload = {"data": {"u_a": None}, "errors": [NOT_FOUND]}
    session, _ = _session(payload, payload, payload)
    with pytest.raises(RuntimeError):
        github.graphql(session, "q")


def test_display_names_keep_resolved_users_when_bot_not_found():
    data = {"u_a": {"login": "a", "name": "Alice"}, "u_pullfrog": None}
    session, _ = _session({"data": data, "errors": [NOT_FOUND]})
    names = github.fetch_display_names(session, ["a", "pullfrog"])
    assert names == {"a": "Alice", "pullfrog": "pullfrog"}
