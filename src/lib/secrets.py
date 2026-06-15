"""JSON secret retrieval via Powertools. NOT importable from AgentCore — container lacks Powertools."""

from aws_lambda_powertools.utilities import parameters

# Secret cache TTL (see docs/implementation-notes.md).
_DEFAULT_MAX_AGE_SECONDS = 300


def get_secret_json(name: str) -> dict:
    """TTL is intentionally fixed — callers cannot override it."""
    return parameters.get_secret(name, transform="json", max_age=_DEFAULT_MAX_AGE_SECONDS)
