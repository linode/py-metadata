import asyncio
import re
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import httpx
import pytest

from linode_metadata.objects.instance import InstanceResponse
from linode_metadata.objects.maintenance import MaintenanceEventsResponse
from linode_metadata.objects.networking import (
    IPv4Networking,
    IPv6Networking,
    NetworkResponse,
)
from linode_metadata.objects.ssh_keys import SSHKeysResponse


_MAX_RETRIES = 5

# Floor the retry delay; an upstream bug can report a Retry-After
# date equal to the current time
_MIN_RETRY_DELAY_SECONDS = 10.0


def _http_date_delay(value: str) -> float | None:
    try:
        retry_at = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None

    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)

    return max(
        _MIN_RETRY_DELAY_SECONDS,
        (retry_at - datetime.now(timezone.utc)).total_seconds(),
    )


def _retry_delay(response: httpx.Response) -> float | None:
    """
    Return the delay in seconds suggested by a rate-limited response,
    or None if the response should not be retried.
    """
    if response.status_code != 429:
        return None

    value = response.headers.get("Retry-After")
    if value is None:
        return None

    try:
        delay = float(value)
    except ValueError:
        return _http_date_delay(value)

    return max(delay, _MIN_RETRY_DELAY_SECONDS)


class RetryingClient(httpx.Client):
    """An httpx.Client honoring Retry-After on 429 responses."""

    def send(self, request, *args, **kwargs) -> httpx.Response:
        response = super().send(request, *args, **kwargs)

        for _ in range(_MAX_RETRIES):
            delay = _retry_delay(response)
            if delay is None:
                break

            response.close()
            time.sleep(delay)
            response = super().send(request, *args, **kwargs)

        return response


class RetryingAsyncClient(httpx.AsyncClient):
    """An httpx.AsyncClient honoring Retry-After on 429 responses."""

    async def send(self, request, *args, **kwargs) -> httpx.Response:
        response = await super().send(request, *args, **kwargs)

        for _ in range(_MAX_RETRIES):
            delay = _retry_delay(response)
            if delay is None:
                break

            await response.aclose()
            await asyncio.sleep(delay)
            response = await super().send(request, *args, **kwargs)

        return response


def inspect_instance_response(instance: InstanceResponse):
    assert isinstance(instance.id, int)
    assert re.match(r"^[A-Za-z\-0-9]+$", instance.label)
    assert re.match(r"^[a-z\-]+$", instance.region)
    assert re.match(r"^[a-z\d\-]+$", instance.type)
    assert isinstance(instance.specs.vcpus, int)
    assert isinstance(instance.specs.memory, int)
    assert isinstance(instance.specs.gpus, int)
    assert isinstance(instance.specs.transfer, int)
    assert isinstance(instance.specs.disk, int)
    assert isinstance(instance.backups.enabled, bool)
    assert instance.backups.status in (None, "pending")
    assert re.match(r"^[a-f\d]+$", instance.host_uuid)
    assert isinstance(instance.tags, list)
    assert isinstance(instance.account_euuid, str)
    assert isinstance(instance.image.id, str)
    assert isinstance(instance.image.label, str)


def inspect_network_response(network: NetworkResponse):
    assert isinstance(network.interfaces, list)
    assert isinstance(network.ipv4, IPv4Networking)
    assert isinstance(network.ipv6, IPv6Networking)
    assert isinstance(network.ipv4.vpc, list)
    assert isinstance(network.ipv6.vpc, list)

    for interface in network.interfaces:
        assert isinstance(interface.id, int)
        if interface.vpc is not None:
            assert (
                interface.vpc.subnet.ipv4 is not None
                or interface.vpc.subnet.ipv6 is not None
            )

    ipv4_pattern = re.compile(r"^\d{1,3}(\.\d{1,3}){3}/\d+$")
    ipv6_pattern = re.compile(r"^[0-9a-fA-F:]+/\d+$")

    for ip in network.ipv4.public:
        assert ipv4_pattern.match(ip)

    for ip in [network.ipv6.slaac, network.ipv6.link_local]:
        if ip is not None:
            assert ipv6_pattern.match(ip)


def inspect_maintenance_events_response(
    response: MaintenanceEventsResponse,
):
    assert isinstance(response.data, list)
    assert isinstance(response.page, int)
    assert isinstance(response.pages, int)
    assert isinstance(response.results, int)

    for event in response.data:
        assert isinstance(event.maintenance_id, int)


def inspect_ssh_keys_response(ssh_keys: SSHKeysResponse):
    # In some cases we may not have an authorized key
    # configured for root
    if len(ssh_keys.users) < 1:
        pytest.skip(
            "The current instance does not have any any SSH keys configured, skipping..."
        )

    ssh_key_pattern = re.compile(
        r"^ssh-(?:rsa|ed25519|ecdsa|dss)\s[A-Za-z0-9+/]+[=]*\s\S*$"
    )

    for name, user in ssh_keys.users.items():
        assert isinstance(name, str)

        for key in user:
            assert isinstance(key, str)
            assert ssh_key_pattern.match(key)
