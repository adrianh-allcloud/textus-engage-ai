"""Tests for lib.secrets — the get_secret_json wrapper."""

from unittest.mock import patch


def test_get_secret_json_returns_parsed_dict():
    from lib.secrets import get_secret_json

    with patch("lib.secrets.parameters.get_secret") as mock_get:
        mock_get.return_value = {"textus_api_key": "k1", "textus_account_slug": "s1"}
        result = get_secret_json("textus/api")

    assert result == {"textus_api_key": "k1", "textus_account_slug": "s1"}
    mock_get.assert_called_once_with("textus/api", transform="json", max_age=300)


def test_get_secret_json_respects_max_age_default():
    """The 300s TTL is the contract — handlers rely on values being fresh
    enough that a rotation propagates within ~5 minutes. Don't change it
    without considering the rotation SLA."""
    from lib.secrets import get_secret_json

    with patch("lib.secrets.parameters.get_secret") as mock_get:
        mock_get.return_value = {}
        get_secret_json("anything")

    _, kwargs = mock_get.call_args
    assert kwargs["max_age"] == 300
