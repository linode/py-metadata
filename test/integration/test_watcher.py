from test.integration.helpers import (
    inspect_instance_response,
    inspect_network_response,
    inspect_ssh_keys_response,
    retry_429,
    retry_429_async,
)

import pytest

from linode_metadata.watcher import AsyncMetadataWatcher, MetadataWatcher


@pytest.mark.asyncio(scope="session")
async def test_watch_instance_async(async_watcher: AsyncMetadataWatcher):
    instance = await retry_429_async(
        lambda: anext(async_watcher.watch_instance())
    )
    inspect_instance_response(instance)


@pytest.mark.asyncio(scope="session")
async def test_watch_network_async(async_watcher: AsyncMetadataWatcher):
    network = await retry_429_async(
        lambda: anext(async_watcher.watch_network())
    )
    inspect_network_response(network)


@pytest.mark.asyncio(scope="session")
async def test_watch_ssh_keys_async(async_watcher: AsyncMetadataWatcher):
    ssh_keys = await retry_429_async(
        lambda: anext(async_watcher.watch_ssh_keys())
    )
    inspect_ssh_keys_response(ssh_keys)


def test_watch_instance(watcher: MetadataWatcher):
    instance = retry_429(lambda: next(watcher.watch_instance()))
    inspect_instance_response(instance)


def test_watch_network(watcher: MetadataWatcher):
    network = retry_429(lambda: next(watcher.watch_network()))
    inspect_network_response(network)


def test_watch_ssh_keys(watcher: MetadataWatcher):
    ssh_keys = retry_429(lambda: next(watcher.watch_ssh_keys()))
    inspect_ssh_keys_response(ssh_keys)
