"""
Data classes related to error handling.
"""

from typing import Any, Optional

__all__ = ["ApiError", "ApiTimeoutError"]


class ApiError(RuntimeError):
    """
    An API Error is any error returned from the API.  These
    typically have a status code in the 400s or 500s.  Most
    often, this will be caused by invalid input to the API.

    :ivar retry_after: Raw ``Retry-After`` response header (delay in seconds
                       or an HTTP date), or ``None`` if absent.
    """

    def __init__(
        self,
        message: Optional[str] = None,
        status: int = 400,
        json: Any = None,
        *,
        retry_after: Optional[str] = None,
    ):
        self.status = status
        self.json = json
        self.retry_after = retry_after
        errors = json.get("errors") if isinstance(json, dict) else None
        self.errors = []
        if isinstance(errors, list):
            self.errors = [
                entry["reason"]
                for entry in errors
                if isinstance(entry, dict)
                and isinstance(entry.get("reason"), str)
            ]

        if message is None:
            message = f"{status}: " + " ".join(
                f"{reason};" for reason in self.errors
            )
        super().__init__(message)


class ApiTimeoutError(RuntimeError):
    """A Linode Metadata API call timeout error"""

    def __init__(self, message: str):
        super().__init__(message)
