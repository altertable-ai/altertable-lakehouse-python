import httpx
import pytest
from pydantic import ValidationError

from altertable_lakehouse import Client, models


@pytest.mark.parametrize("running", [True, False])
def test_get_query_accepts_http_logs_with_and_without_top_level_progress(running):
    payload = {
        "uuid": "03dc0291-ca25-439b-ab3c-4d76b6cd0892",
        "start_time": "2026-10-21T12:47:00.38332771Z",
        "end_time": None if running else "2026-10-21T12:48:00Z",
        "duration_ms": None if running else 60000,
        "query": "SELECT 1",
        "client_interface": "HTTP",
        "visible": True,
        "stats": None,
        "threads": 32,
        "fingerprint": None if running else 9223372036854775807,
        "session_catalog": "catalog",
        "session_schema": "main",
    }
    progress = {"percentage": 30.001, "rows_processed": 30000872, "total_rows": 99997499}
    if running:
        payload.update(progress)

    def handler(request):
        assert request.method == "GET"
        assert request.url.path == "/query/query-id"
        return httpx.Response(200, json=payload)

    client = Client(token="test-token")
    with httpx.Client(transport=httpx.MockTransport(handler), base_url=client.base_url) as transport:
        client._client.close()
        client._client = transport
        log = client.get_query("query-id")

    assert log.client_interface is models.SessionKind.HTTP
    assert log.stats is None
    assert (log.threads, log.fingerprint, log.session_catalog, log.session_schema) == (
        32, None if running else 9223372036854775807, "catalog", "main"
    )
    serialized = log.model_dump(exclude_none=True)
    assert "progress" not in serialized
    for key, value in progress.items():
        assert getattr(log, key) == (value if running else None)
        assert (key in serialized) is running


@pytest.mark.parametrize("field", ["rows_processed", "total_rows"])
def test_query_log_rejects_negative_row_counts(field):
    with pytest.raises(ValidationError):
        models.QueryLogResponse(
            uuid="query-id", start_time="2026-10-21T12:47:00Z", query="SELECT 1",
            client_interface="HTTP", visible=True,
            **{field: -1},
        )


@pytest.mark.parametrize("legacy_session", [False, True])
def test_cancel_query_only_sends_session_when_explicitly_supplied(legacy_session):
    def handler(request):
        assert request.method == "DELETE"
        assert request.url.path == "/query/query-id"
        assert dict(request.url.params) == ({"session_id": "legacy-session"} if legacy_session else {})
        return httpx.Response(200, json={"cancelled": True, "message": "cancelled"})

    client = Client(token="test-token")
    with httpx.Client(transport=httpx.MockTransport(handler), base_url=client.base_url) as transport:
        client._client.close()
        client._client = transport
        result = client.cancel_query("query-id", "legacy-session") if legacy_session else client.cancel_query("query-id")
    assert result.cancelled is True
