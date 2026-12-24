import httpx2
import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient
from linode_metadata.objects.error import ApiError

RATE_LIMITED = b'{"errors": [{"reason": "Rate limited"}]}'


@pytest.fixture(
    params=[
        (RATE_LIMITED, "10", ["Rate limited"]),
        (RATE_LIMITED, "Wed, 09 Dec 2026 20:35:00 GMT", ["Rate limited"]),
        (RATE_LIMITED, None, ["Rate limited"]),
        (b"null", "10", []),
        (b'{"errors": null}', "10", []),
        (b'{"errors": 42}', "10", []),
        (
            b'{"errors": [null, {}, {"reason": 1}, {"reason": "Busy"}]}',
            "10",
            ["Busy"],
        ),
        (b"not JSON", "10", []),
        (b"\xff", "10", []),
    ]
)
def rate_limited_response(request):
    body, retry_after, reasons = request.param
    headers = {"Retry-After": retry_after} if retry_after is not None else {}
    transport = httpx2.MockTransport(
        lambda _: httpx2.Response(429, content=body, headers=headers)
    )
    return transport, retry_after, reasons


def test_api_error_retry_after(rate_limited_response):
    transport, retry_after, reasons = rate_limited_response
    with httpx2.Client(transport=transport) as http_client:
        client = MetadataClient(
            client=http_client, token="test-token", managed_token=False
        )
        with pytest.raises(ApiError) as exc:
            client.get_instance()

    assert exc.value.status == 429
    assert exc.value.errors == reasons
    assert str(exc.value) == "429: " + " ".join(
        f"{reason};" for reason in reasons
    )
    assert exc.value.retry_after == retry_after


@pytest.mark.asyncio
async def test_api_error_retry_after_async(rate_limited_response):
    transport, retry_after, reasons = rate_limited_response
    async with httpx2.AsyncClient(transport=transport) as http_client:
        client = AsyncMetadataClient(
            client=http_client, token="test-token", managed_token=False
        )
        with pytest.raises(ApiError) as exc:
            await client.get_instance()

    assert exc.value.status == 429
    assert exc.value.errors == reasons
    assert str(exc.value) == "429: " + " ".join(
        f"{reason};" for reason in reasons
    )
    assert exc.value.retry_after == retry_after
