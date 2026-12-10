from test.integration.helpers import (
    inspect_instance_response,
    retry_429,
    retry_429_async,
)

import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient


def test_get_instance_info(client: MetadataClient):
    instance = retry_429(client.get_instance)
    inspect_instance_response(instance)


@pytest.mark.asyncio(scope="session")
async def test_async_get_instance_info(async_client: AsyncMetadataClient):
    instance = await retry_429_async(async_client.get_instance)
    inspect_instance_response(instance)
