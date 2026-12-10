from test.integration.helpers import (
    inspect_ssh_keys_response,
    retry_429,
    retry_429_async,
)

import pytest

from linode_metadata import AsyncMetadataClient, MetadataClient


def test_get_ssh_keys_sync(client: MetadataClient):
    ssh_keys = retry_429(client.get_ssh_keys)
    inspect_ssh_keys_response(ssh_keys)


@pytest.mark.asyncio(scope="session")
async def test_get_ssh_keys(async_client: AsyncMetadataClient):
    ssh_keys = await retry_429_async(async_client.get_ssh_keys)
    inspect_ssh_keys_response(ssh_keys)
