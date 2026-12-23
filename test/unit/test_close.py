import pytest

from linode_metadata import AsyncMetadataClient


@pytest.mark.asyncio
async def test_async_close_closes_http_client():
    client = AsyncMetadataClient()
    assert not client.client.is_closed

    await client.close()

    assert client.client.is_closed
