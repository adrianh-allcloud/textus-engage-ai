"""JSON secret retrieval via Powertools. NOT importable from AgentCore — container lacks Powertools."""

from aws_lambda_powertools.utilities import parameters

# Cache fetched secrets for 5 minutes. Long enough that we don't pay the
# Secrets Manager API on every cold start; short enough that a rotated
# secret propagates to all warm containers within ~5 min worst case.
_DEFAULT_MAX_AGE_SECONDS = 300


def get_secret_json(name: str) -> dict:
    """TTL is intentionally fixed — callers cannot override it."""
    return parameters.get_secret(name, transform="json", max_age=_DEFAULT_MAX_AGE_SECONDS)
