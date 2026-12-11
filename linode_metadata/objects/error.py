"""
Data classes related to error handling.
"""

from typing import Optional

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
        message: str,
        status: int = 400,
        json: Optional[dict] = None,
        *,
        retry_after: Optional[str] = None,
    ):
        super().__init__(message)
        self.status = status
        self.json = json
        self.retry_after = retry_after
        self.errors = []
        if json and "errors" in json and isinstance(json["errors"], list):
            self.errors = [e["reason"] for e in json["errors"]]


class ApiTimeoutError(RuntimeError):
    """A Linode Metadata API call timeout error"""

    def __init__(self, message: str):
        super().__init__(message)
