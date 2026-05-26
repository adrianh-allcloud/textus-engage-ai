"""Tests for lib.http — TextUs-style HTTP response classifier."""

from types import SimpleNamespace


def _resp(status: int) -> SimpleNamespace:
    """Minimal stand-in for an urllib3 HTTPResponse — only .status is read."""
    return SimpleNamespace(status=status)


def test_classify_201_is_success():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(201)) is TextusResponse.SUCCESS


def test_classify_200_is_success():
    """TextUs uses 201 for create, but 200 is also valid 2xx success."""
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(200)) is TextusResponse.SUCCESS


def test_classify_400_is_rejected():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(400)) is TextusResponse.REJECTED


def test_classify_404_is_rejected():
    """We don't have a separate NOT_FOUND case for TextUs — 404 is just
    a 4xx rejection like any other. Distinguishing 404 from 422 is the
    caller's job if they need to."""
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(404)) is TextusResponse.REJECTED


def test_classify_500_is_retry():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(500)) is TextusResponse.RETRY


def test_classify_503_is_retry():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(503)) is TextusResponse.RETRY


def test_classify_300_is_unknown():
    """3xx redirects are neither success nor failure in TextUs's API —
    they shouldn't occur in practice but if they do, surface as UNKNOWN
    so the caller logs loudly instead of silently mishandling."""
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(301)) is TextusResponse.UNKNOWN
