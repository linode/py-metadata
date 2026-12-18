import httpx2
import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient
from linode_metadata.objects.error import ApiTimeoutError


@pytest.fixture
def timeout_transport():
    def handler(request):
        raise httpx2.ConnectTimeout("Connection timed out", request=request)

    return httpx2.MockTransport(handler)


def test_check_connection_translates_timeout(timeout_transport):
    with MetadataClient(
        client=httpx2.Client(transport=timeout_transport), managed_token=False
    ) as client:
        with pytest.raises(ApiTimeoutError):
            client.check_connection()


@pytest.mark.asyncio
async def test_check_connection_translates_timeout_async(timeout_transport):
    async with AsyncMetadataClient(
        client=httpx2.AsyncClient(transport=timeout_transport),
        managed_token=False,
    ) as client:
        with pytest.raises(ApiTimeoutError):
            await client.check_connection()
