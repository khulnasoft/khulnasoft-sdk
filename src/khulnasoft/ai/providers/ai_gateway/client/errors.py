"""KhulnaSoft AI Gateway client error hierarchy.

Maps HTTP error responses from the gateway server to typed Python exceptions.
Each error class corresponds to a specific ``error.type`` value in the
gateway's JSON error response format::

    {
      "error": {
        "message": "...",
        "type": "authentication_error" | "invalid_request_error" | ...,
        "param": ...,
        "code": ...
      },
      "generationId": "..."
    }
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, Self

if TYPE_CHECKING:
    from ._client import AuthMethod

_KEY_URL = "https://khulnasoft.com/d?to=%2F%5Bteam%5D%2F%7E%2Fai%2Fapi-keys"


# ---------------------------------------------------------------------------
# Base class
# ---------------------------------------------------------------------------


class GatewayError(Exception):
    """Base class for all KhulnaSoft AI Gateway client errors."""

    type: str | None = "gateway_error"
    status_code: int
    generation_id: str | None
    is_retryable: bool
    response_body: Any = None
    """Full HTTP error response body from the gateway (parsed JSON when
    possible, else the raw text).

    The gateway includes provider routing/fallback details here -- which
    backends it tried and how each one failed -- so the whole body is
    retained rather than just the extracted ``message``/``type``.
    """

    def __init__(
        self,
        message: str = "",
        *,
        status_code: int = 500,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        display = f"{message} [{generation_id}]" if generation_id else message
        super().__init__(display)
        self.message = display
        self.status_code = status_code
        self.generation_id = generation_id
        self.response_body = response_body
        self.is_retryable = (
            status_code in {408, 409, 429} or status_code >= 500
            if is_retryable is None
            else is_retryable
        )


# ---------------------------------------------------------------------------
# Concrete errors — thin subclasses that set type + default status_code
# ---------------------------------------------------------------------------


class GatewayAuthenticationError(GatewayError):
    """Authentication failed (HTTP 401)."""

    type: str | None = "authentication_error"

    def __init__(
        self,
        message: str = "Authentication failed",
        *,
        status_code: int = 401,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            generation_id=generation_id,
            is_retryable=is_retryable,
            response_body=response_body,
        )

    @classmethod
    def create_contextual(
        cls,
        *,
        auth_method: AuthMethod | None,
        status_code: int = 401,
        generation_id: str | None = None,
    ) -> Self:
        if auth_method is None:
            message = "No authentication method configured"
        else:
            message = f"Authentication failed using {auth_method!r}"
        return cls(
            message=message,
            status_code=status_code,
            generation_id=generation_id,
        )


class GatewayInvalidRequestError(GatewayError):
    """The gateway rejected the request (HTTP 400)."""

    type: str | None = "invalid_request_error"

    def __init__(
        self,
        message: str = "Invalid request",
        *,
        status_code: int = 400,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            generation_id=generation_id,
            is_retryable=is_retryable,
            response_body=response_body,
        )


class GatewayRateLimitError(GatewayError):
    """The gateway rate limit was exceeded (HTTP 429)."""

    type: str | None = "rate_limit_error"

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        *,
        status_code: int = 429,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            generation_id=generation_id,
            is_retryable=is_retryable,
            response_body=response_body,
        )


class GatewayModelNotFoundError(GatewayError):
    """The requested model is not available on the gateway (HTTP 404)."""

    type: str | None = "model_not_found"

    def __init__(
        self,
        message: str = "Model not found",
        *,
        model_id: str | None = None,
        status_code: int = 404,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            generation_id=generation_id,
            is_retryable=is_retryable,
            response_body=response_body,
        )
        self.model_id = model_id


class GatewayInternalServerError(GatewayError):
    """The gateway or an upstream provider failed (HTTP 5xx)."""

    type: str | None = "internal_server_error"

    def __init__(
        self,
        message: str = "Internal server error",
        *,
        status_code: int = 500,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            generation_id=generation_id,
            is_retryable=is_retryable,
            response_body=response_body,
        )


class GatewayResponseError(GatewayError):
    """The gateway returned an error response that matches no specific type."""

    type: str | None = "response_error"


class GatewayTimeoutError(GatewayError):
    """The gateway request timed out."""

    type: str | None = "timeout_error"

    def __init__(
        self,
        message: str = "Gateway request timed out",
        *,
        status_code: int = 408,
        generation_id: str | None = None,
        is_retryable: bool | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            generation_id=generation_id,
            is_retryable=is_retryable,
            response_body=response_body,
        )


_ERROR_TYPE_MAP: dict[str, type[GatewayError]] = {
    "authentication_error": GatewayAuthenticationError,
    "invalid_request_error": GatewayInvalidRequestError,
    "rate_limit_error": GatewayRateLimitError,
    "model_not_found": GatewayModelNotFoundError,
    "internal_server_error": GatewayInternalServerError,
}


def _error_class_for_status(status_code: int) -> type[GatewayError]:
    if status_code in {401, 403}:
        return GatewayAuthenticationError
    if status_code == 408:
        return GatewayTimeoutError
    if status_code == 429:
        return GatewayRateLimitError
    if status_code == 404:
        return GatewayModelNotFoundError
    if status_code >= 500:
        return GatewayInternalServerError
    return GatewayResponseError


def create_gateway_error(
    *,
    response_body: str,
    status_code: int,
    auth_method: AuthMethod | None = None,
) -> GatewayError:
    """Build the most specific ``GatewayError`` for an HTTP error response.

    Parses the gateway's ``{"error": {...}, "generationId": "..."}`` JSON
    envelope when possible and falls back to the HTTP status code.
    """
    message = ""
    error_type: str | None = None
    generation_id: str | None = None
    try:
        data = json.loads(response_body)
    except ValueError:
        data = None
    if isinstance(data, dict):
        error = data.get("error")
        if isinstance(error, dict):
            raw_message = error.get("message")
            if isinstance(raw_message, str):
                message = raw_message
            raw_type = error.get("type")
            if isinstance(raw_type, str):
                error_type = raw_type
        raw_generation_id = data.get("generationId") or data.get("generation_id")
        if isinstance(raw_generation_id, str):
            generation_id = raw_generation_id
    if not message:
        message = f"Gateway request failed with status {status_code}"

    cls = _ERROR_TYPE_MAP.get(error_type or "", _error_class_for_status(status_code))
    if cls is GatewayAuthenticationError and not message:
        return GatewayAuthenticationError.create_contextual(
            auth_method=auth_method,
            status_code=status_code,
            generation_id=generation_id,
        )
    return cls(
        message,
        status_code=status_code,
        generation_id=generation_id,
        response_body=response_body,
    )
