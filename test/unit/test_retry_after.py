import httpx2
import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient
from linode_metadata.objects.error import ApiError


@pytest.fixture(params=["10", "Wed, 09 Dec 2026 20:35:00 GMT", None])
def rate_limited_response(request):
    retry_after = request.param
    headers = {"Retry-After": retry_after} if retry_after is not None else {}
    transport = httpx2.MockTransport(
        lambda _: httpx2.Response(
            429, json={"errors": [{"reason": "Rate limited"}]}, headers=headers
        )
    )
    return transport, retry_after


def test_api_error_retry_after(rate_limited_response):
    transport, retry_after = rate_limited_response
    with httpx2.Client(transport=transport) as http_client:
        client = MetadataClient(
            client=http_client, token="test-token", managed_token=False
        )
        with pytest.raises(ApiError) as exc:
            client.get_instance()

    assert exc.value.status == 429
    assert exc.value.errors == ["Rate limited"]
    assert exc.value.retry_after == retry_after


@pytest.mark.asyncio
async def test_api_error_retry_after_async(rate_limited_response):
    transport, retry_after = rate_limited_response
    async with httpx2.AsyncClient(transport=transport) as http_client:
        client = AsyncMetadataClient(
            client=http_client, token="test-token", managed_token=False
        )
        with pytest.raises(ApiError) as exc:
            await client.get_instance()

    assert exc.value.status == 429
    assert exc.value.errors == ["Rate limited"]
    assert exc.value.retry_after == retry_after
