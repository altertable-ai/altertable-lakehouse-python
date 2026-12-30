import httpx
import pytest

from altertable_lakehouse import Client


def client_expecting(method, path, payload):
    def reply(request):
        assert (request.method, request.url.raw_path.decode()) == (method, path)
        return httpx.Response(200, json=payload)

    client = Client(token="test-token")
    client._client.close()
    client._client = httpx.Client(
        base_url="https://example.test", transport=httpx.MockTransport(reply)
    )
    return client


@pytest.mark.parametrize(
    "live, path, state",
    [
        (
            True,
            "/query/query-id?live=true",
            {"stats": None, "percentage": 30.001, "rows_processed": 30000872, "total_rows": 99997499},
        ),
        (
            False,
            "/query/query-id",
            {"stats": {"scan": {}}, "duration_ms": 60000, "fingerprint": 9223372036854775807},
        ),
    ],
    ids=["running", "finished"],
)
def test_get_query_keeps_every_field_of_an_http_log(live, path, state):
    payload = {
        "uuid": "03dc0291-ca25-439b-ab3c-4d76b6cd0892",
        "start_time": "2026-10-21T12:47:00.38332771Z",
        "query": "SELECT 1",
        "client_interface": "HTTP",
        "visible": True,
        "threads": 32,
        "session_catalog": "catalog",
        "session_schema": "main",
        **state,
    }

    log = client_expecting("GET", path, payload).get_query("query-id", live=live)

    assert log.model_dump(exclude_unset=True) == payload


@pytest.mark.parametrize(
    "session, path",
    [((), "/query/query-id"), (("legacy",), "/query/query-id?session_id=legacy")],
)
def test_cancel_query_sends_a_session_only_when_given(session, path):
    client = client_expecting("DELETE", path, {"cancelled": True, "message": "cancelled"})

    assert client.cancel_query("query-id", *session).cancelled
