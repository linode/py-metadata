import asyncio
import time
from datetime import datetime

import pytest

from linode_metadata import MetadataClient
from linode_metadata.metadata_client import AsyncMetadataClient
from linode_metadata.objects.error import ApiError
from linode_metadata.objects.token import MetadataToken
from test.integration.helpers import retry_429, retry_429_async


@pytest.fixture
def invalid_token():
    return "1234randominvalidtoken"


def inspect_token(token: MetadataToken):
    assert isinstance(token.token, bytes)
    assert isinstance(token.expiry_seconds, int)
    assert isinstance(token.created, datetime)

    assert len(token.token) == 64

    assert token.expiry_seconds == 3600


def test_generate_and_use_new_metadata_token(client_unmanaged: MetadataClient):
    client = client_unmanaged

    new_token = retry_429(client.generate_token)
    inspect_token(new_token)

    client.set_token(token=new_token.token)

    # try sending api request using new token
    network = retry_429(client.get_network)
    assert network is not None


@pytest.mark.asyncio(scope="session")
async def test_generate_and_use_new_metadata_token_async(
    async_client_unmanaged: AsyncMetadataClient,
):
    client = async_client_unmanaged

    new_token = await retry_429_async(client.generate_token)
    inspect_token(new_token)

    client.set_token(token=new_token.token)

    # try sending api request using new token
    network = await retry_429_async(client.get_network)
    assert network is not None


def test_verify_error_thrown_when_using_invalid_api_token(
    client_unmanaged: MetadataClient,
    invalid_token: str,
):
    client = client_unmanaged

    client.set_token(token=invalid_token)

    with pytest.raises(ApiError) as excinfo:
        retry_429(client.get_network)

    assert excinfo.value.status == 401
    assert "Unauthorized" in str(excinfo.value.json)

    # refresh token and verify connection don't throw error after
    retry_429(client.refresh_token)

    network = retry_429(client.get_network)
    assert network is not None


@pytest.mark.asyncio(scope="session")
async def test_verify_error_thrown_when_using_invalid_api_token_async(
    async_client_unmanaged: AsyncMetadataClient, invalid_token: str
):
    client = async_client_unmanaged

    client.set_token(token=invalid_token)

    with pytest.raises(ApiError) as excinfo:
        await retry_429_async(client.get_network)

    assert excinfo.value.status == 401
    assert "Unauthorized" in str(excinfo.value.json)

    # refresh token and verify connection don't throw error after
    await retry_429_async(client.refresh_token)

    network = await retry_429_async(client.get_network)
    assert network is not None


def test_unmanaged_token_expire(client_unmanaged: MetadataClient):
    client = client_unmanaged

    retry_429(lambda: client.refresh_token(expiry_seconds=1))

    time.sleep(2)

    with pytest.raises(ApiError) as excinfo:
        retry_429(client.get_network)

    assert excinfo.value.status == 401
    assert "Unauthorized" in str(excinfo.value.json)


@pytest.mark.asyncio(scope="session")
async def test_unmanaged_token_expire_async(
    async_client_unmanaged: AsyncMetadataClient,
):
    client = async_client_unmanaged

    await retry_429_async(lambda: client.refresh_token(expiry_seconds=1))
    await asyncio.sleep(2)

    with pytest.raises(ApiError) as excinfo:
        await retry_429_async(client.get_network)

    assert excinfo.value.status == 401
    assert "Unauthorized" in str(excinfo.value.json)


def test_managed_token_auto_refresh():
    client = MetadataClient(managed_token_expiry_seconds=1)

    # Ensure the initial token is generated properly
    instance = retry_429(client.get_instance)
    assert instance is not None

    time.sleep(2)

    # Ensure the token is automatically refreshed
    networking = retry_429(client.get_network)
    assert networking is not None


@pytest.mark.asyncio(scope="session")
async def test_managed_token_auto_refresh_async():
    client = AsyncMetadataClient(managed_token_expiry_seconds=1)

    # Ensure the initial token is generated properly
    instance = await retry_429_async(client.get_instance)
    assert instance is not None

    await asyncio.sleep(2)

    # Ensure the token is automatically refreshed
    networking = await retry_429_async(client.get_network)
    assert networking is not None
