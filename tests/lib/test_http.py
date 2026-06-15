"""Tests for lib.http — TextUs-style HTTP response classifier."""

from types import SimpleNamespace


def _resp(status: int) -> SimpleNamespace:
    """Stand-in for an urllib3 HTTPResponse — only .status is read."""
    return SimpleNamespace(status=status)


def test_classify_201_is_success():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(201)) is TextusResponse.SUCCESS


def test_classify_200_is_success():
    """200 is valid 2xx success (TextUs uses 201 for create)."""
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(200)) is TextusResponse.SUCCESS


def test_classify_400_is_rejected():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(400)) is TextusResponse.REJECTED


def test_classify_404_is_rejected():
    """404 is just a 4xx rejection — no separate NOT_FOUND case."""
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(404)) is TextusResponse.REJECTED


def test_classify_500_is_retry():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(500)) is TextusResponse.RETRY


def test_classify_503_is_retry():
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(503)) is TextusResponse.RETRY


def test_classify_300_is_unknown():
    """3xx redirects surface as UNKNOWN rather than success or failure."""
    from lib.http import classify_textus_response, TextusResponse
    assert classify_textus_response(_resp(301)) is TextusResponse.UNKNOWN
