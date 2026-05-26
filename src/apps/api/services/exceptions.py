"""Domain exceptions raised by services and translated to HTTP errors by routes."""


class ServiceError(Exception):
    """Base for all service-layer exceptions."""


# Auth
class InvalidWebhookSignature(ServiceError):
    """The provider HMAC signature did not match. → 401."""


class InvalidPayload(ServiceError):
    """The request body was not valid JSON (or was malformed). → 400."""


# Lead context
class LeadNotFound(ServiceError):
    """No Lead row for the given lead_id. → 404."""


# Upstream HTTP
class UpstreamNotFound(ServiceError):
    """The upstream system reported the resource doesn't exist. → 404."""


class UpstreamTimeout(ServiceError):
    """The upstream call timed out. → 504."""


class UpstreamConnectionError(ServiceError):
    """We couldn't reach the upstream system. → 502."""


class UpstreamRejected(ServiceError):
    """The upstream rejected the request (4xx). → 400."""


class UpstreamServerError(ServiceError):
    """The upstream returned 5xx. → 502."""


# Configuration
class ServiceMisconfigured(ServiceError):
    """A required secret or env var is missing. → 500."""
