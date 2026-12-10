from test.integration import helpers

import httpx
import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient
from linode_metadata.objects.error import ApiError


@pytest.fixture(params=["10", "Wed, 09 Dec 2026 20:35:00 GMT", None])
def rate_limited_response(request):
    retry_after = request.param
    headers = {"Retry-After": retry_after} if retry_after is not None else {}
    transport = httpx.MockTransport(
        lambda _: httpx.Response(
            429, json={"errors": [{"reason": "Rate limited"}]}, headers=headers
        )
    )
    return transport, retry_after


def test_api_error_retry_after(rate_limited_response):
    transport, retry_after = rate_limited_response
    with httpx.Client(transport=transport) as http_client:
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
    async with httpx.AsyncClient(transport=transport) as http_client:
        client = AsyncMetadataClient(
            client=http_client, token="test-token", managed_token=False
        )
        with pytest.raises(ApiError) as exc:
            await client.get_instance()

    assert exc.value.status == 429
    assert exc.value.errors == ["Rate limited"]
    assert exc.value.retry_after == retry_after


@pytest.mark.asyncio
@pytest.mark.parametrize("is_async", [False, True])
@pytest.mark.parametrize("use_watcher", [False, True])
async def test_retry_429_stops_after_five_retries(
    is_async, use_watcher, monkeypatch
):
    requests = []
    delays = []

    def handler(request):
        requests.append(request.url.path)
        return httpx.Response(429, headers={"Retry-After": "0"})

    async def sleep(delay):
        delays.append(delay)

    transport = httpx.MockTransport(handler)
    with pytest.raises(RuntimeError if use_watcher else ApiError) as exc:
        if is_async:
            monkeypatch.setattr(helpers.asyncio, "sleep", sleep)
            async with httpx.AsyncClient(transport=transport) as http_client:
                client = AsyncMetadataClient(client=http_client)
                if use_watcher:
                    watcher = client.get_watcher()
                    await helpers.retry_429_async(
                        lambda: anext(watcher.watch_instance())
                    )
                else:
                    await helpers.retry_429_async(client.get_instance)
        else:
            monkeypatch.setattr(helpers.time, "sleep", delays.append)
            with httpx.Client(transport=transport) as http_client:
                client = MetadataClient(client=http_client)
                if use_watcher:
                    watcher = client.get_watcher()
                    helpers.retry_429(lambda: next(watcher.watch_instance()))
                else:
                    helpers.retry_429(client.get_instance)

    error = exc.value.__cause__ if use_watcher else exc.value
    assert isinstance(error, ApiError)
    assert error.status == 429
    assert requests == ["/v1/token"] * 6
    assert delays == [10.0] * 5
