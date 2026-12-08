import pytest

from altertable_lakehouse import Client


def test_close_releases_the_owned_http_client():
    client = Client(token="test-token")
    try:
        client.close()
        client.close()
        assert client._client.is_closed
    finally:
        client._client.close()


def test_context_manager_releases_the_http_client_when_the_body_raises():
    client = Client(token="test-token")
    try:
        with (
            pytest.raises(RuntimeError, match="query processing failed"),
            client as active_client,
        ):
            assert active_client is client
            assert not active_client._client.is_closed
            raise RuntimeError("query processing failed")

        assert client._client.is_closed
    finally:
        client._client.close()
