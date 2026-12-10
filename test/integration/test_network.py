from test.integration.helpers import (
    inspect_network_response,
    retry_429,
    retry_429_async,
)

import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient


def test_get_network_info(client: MetadataClient):
    network = retry_429(client.get_network)
    inspect_network_response(network)


@pytest.mark.asyncio(scope="session")
async def test_async_get_network_info(async_client: AsyncMetadataClient):
    network = await retry_429_async(async_client.get_network)
    inspect_network_response(network)
