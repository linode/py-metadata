Error Objects
================

When an HTTP error response includes ``Retry-After``, ``ApiError.retry_after``
preserves the header as sent by the service. The client does not interpret the
header or automatically retry the request.

The client raises ``ApiError`` even when the error body is missing or malformed.
``ApiError.errors`` contains only the string reasons from valid error entries.
``ApiError.json`` preserves the decoded body, including malformed entries.
If no message is supplied, ``ApiError`` builds one from the status and valid reasons.

.. automodule:: linode_metadata.objects.error
    :members:
    :undoc-members:
