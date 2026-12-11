Error Objects
================

When an HTTP error response includes ``Retry-After``, ``ApiError.retry_after``
preserves the header as sent by the service. The client does not interpret the
header or automatically retry the request.

.. automodule:: linode_metadata.objects.error
    :members:
    :undoc-members:
