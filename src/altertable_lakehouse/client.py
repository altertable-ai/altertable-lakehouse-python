import os
import json
import base64
import ssl
import httpx
from typing import Any, BinaryIO, Iterable, Iterator, Optional, Union, Tuple, NoReturn
from .models import (
    AppendRequestSingle,
    AppendRequestBatch,
    AppendResponse,
    TaskResponse,
    QueryRequest,
    QueryLogResponse,
    CancelQueryResponse,
    ValidateRequest,
    ValidateResponse,
    AutocompleteRequest,
    AutocompleteResponse,
    QueryMetadata,
    QueryResult,
    UploadMode,
    ComputeSize,
)
from .errors import (
    AuthError,
    BadRequestError,
    NetworkError,
    TimeoutError,
    ParseError,
    QueryError,
    ApiError,
    ConfigurationError,
    AltertableLakehouseError,
)


UploadContent = Union[bytes, BinaryIO, Iterable[bytes]]


class Client:
    def __init__(
        self,
        base_url: str = "https://api.altertable.ai",
        username: Optional[str] = None,
        password: Optional[str] = None,
        token: Optional[str] = None,
        timeout: float = 30.0,
        user_agent_suffix: Optional[str] = None,
        verify: Union[bool, ssl.SSLContext] = True,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        auth_token = None
        if token:
            auth_token = token
        elif username and password:
            auth_token = base64.b64encode(f"{username}:{password}".encode()).decode()
        elif "ALTERTABLE_BASIC_AUTH_TOKEN" in os.environ:
            auth_token = os.environ["ALTERTABLE_BASIC_AUTH_TOKEN"]
        elif "ALTERTABLE_USERNAME" in os.environ and "ALTERTABLE_PASSWORD" in os.environ:
            u = os.environ["ALTERTABLE_USERNAME"]
            p = os.environ["ALTERTABLE_PASSWORD"]
            auth_token = base64.b64encode(f"{u}:{p}".encode()).decode()

        if not auth_token:
            raise ConfigurationError("No credentials provided.")

        ua = "altertable-lakehouse-python/0.1.0"
        if user_agent_suffix:
            ua += f" {user_agent_suffix}"

        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            verify=verify,
            headers={
                "Authorization": f"Basic {auth_token}",
                "User-Agent": ua,
            },
        )

    def close(self) -> None:
        """Close the underlying HTTP client and release its connections."""
        self._client.close()

    def __enter__(self) -> "Client":
        return self

    def __exit__(
        self,
        _exc_type: object,
        _exc_value: object,
        _traceback: object,
    ) -> None:
        self.close()

    def _handle_error(self, e: Exception) -> NoReturn:
        if isinstance(e, httpx.TimeoutException):
            raise TimeoutError("Request timed out", e)
        if isinstance(e, httpx.RequestError):
            raise NetworkError(f"Network error: {str(e)}", e)
        raise AltertableLakehouseError(f"Unexpected error: {str(e)}", e)

    def _check_response(self, response: httpx.Response) -> None:
        if response.is_success:
            return
        if response.status_code == 401:
            raise AuthError("Unauthorized", response.status_code)
        # Read streamed error bodies before accessing .text.
        response.read()
        if response.status_code == 400:
            raise BadRequestError(response.text, response.status_code)
        raise ApiError(response.text, response.status_code)

    def append(
        self,
        catalog: str,
        schema: str,
        table: str,
        data: Union[AppendRequestSingle, AppendRequestBatch],
        sync: Optional[bool] = None,
    ) -> AppendResponse:
        try:
            payload = data.model_dump() if hasattr(data, "model_dump") else data
            params = {"catalog": catalog, "schema": schema, "table": table}
            if sync is not None:
                params["sync"] = "true" if sync else "false"
            res = self._client.post("/append", params=params, json=payload)
            self._check_response(res)
            return AppendResponse(**res.json())
        except httpx.RequestError as e:
            self._handle_error(e)

    def get_task(self, task_id: str) -> TaskResponse:
        try:
            res = self._client.get(f"/tasks/{task_id}")
            self._check_response(res)
            return TaskResponse(**res.json())
        except httpx.RequestError as e:
            self._handle_error(e)

    def upsert(
        self,
        catalog: str,
        schema: str,
        table: str,
        content: UploadContent,
        primary_key: str,
        cursor_field: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> None:
        params = {
            "catalog": catalog,
            "schema": schema,
            "table": table,
            "primary_key": primary_key,
        }
        if cursor_field is not None:
            params["cursor_field"] = cursor_field
        headers = {"Content-Type": content_type} if content_type else None
        try:
            res = self._client.post(
                "/upsert",
                params=params,
                content=content,
                headers=headers,
            )
            self._check_response(res)
        except httpx.RequestError as e:
            self._handle_error(e)

    def upload(
        self,
        catalog: str,
        schema: str,
        table: str,
        mode: UploadMode,
        content: UploadContent,
        content_type: Optional[str] = None,
    ) -> None:
        """Upload CSV, JSON, or Parquet bytes using the requested table mode."""
        params = {
            "catalog": catalog,
            "schema": schema,
            "table": table,
            "mode": mode.value,
        }
        headers = {"Content-Type": content_type} if content_type else None
        try:
            res = self._client.post(
                "/upload",
                params=params,
                content=content,
                headers=headers,
            )
            self._check_response(res)
        except httpx.RequestError as e:
            self._handle_error(e)

    def get_query(self, query_id: str, live: bool = False) -> QueryLogResponse:
        """Get a query log; `live` skips the query history, so polling uses no compute."""
        try:
            res = self._client.get(f"/query/{query_id}", params={"live": True} if live else None)
            self._check_response(res)
            return QueryLogResponse(**res.json())
        except httpx.RequestError as e:
            self._handle_error(e)

    def cancel_query(self, query_id: str, session_id: Optional[str] = None) -> CancelQueryResponse:
        """Cancel by query ID; optionally forward a legacy server session ID."""
        try:
            params = {"session_id": session_id} if session_id is not None else None
            res = self._client.delete(f"/query/{query_id}", params=params)
            self._check_response(res)
            return CancelQueryResponse(**res.json())
        except httpx.RequestError as e:
            self._handle_error(e)

    def validate(self, request: ValidateRequest) -> ValidateResponse:
        try:
            payload = request.model_dump(exclude_none=True, by_alias=True)
            res = self._client.post("/validate", json=payload)
            self._check_response(res)
            return ValidateResponse(**res.json())
        except httpx.RequestError as e:
            self._handle_error(e)

    def autocomplete(self, request: AutocompleteRequest) -> AutocompleteResponse:
        payload = request.model_dump(exclude_none=True, by_alias=True)
        try:
            res = self._client.post("/autocomplete", json=payload)
            self._check_response(res)
            return AutocompleteResponse(**res.json())
        except httpx.RequestError as e:
            self._handle_error(e)

    def query(self, request: QueryRequest) -> Tuple[QueryMetadata, list[Any], Iterator[Any]]:
        if request.compute_size == ComputeSize.AUTO and request.session_id:
            raise ConfigurationError("compute_size AUTO cannot be combined with session_id")

        payload = request.model_dump(exclude_none=True, by_alias=True)
        res: Optional[httpx.Response] = None
        try:
            req = self._client.build_request(
                "POST",
                "/query",
                json=payload,
                headers={"Accept": "application/x-ndjson"},
            )
            res = self._client.send(req, stream=True)
            self._check_response(res)

            line_index = 0
            line_iter = res.iter_lines()

            def next_item() -> Optional[Any]:
                nonlocal line_index
                for line in line_iter:
                    if not line.strip():
                        continue
                    line_index += 1
                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise ParseError("Failed to parse NDJSON line", line_index, line) from exc
                    if line_index > 1 and isinstance(item, dict) and isinstance(item.get("error"), str):
                        raise QueryError(item["error"], line_index, json.dumps(item))
                    return item
                return None

            def raise_if_stream_error(item: Any) -> None:
                if isinstance(item, dict) and isinstance(item.get("error"), str):
                    raise QueryError(item["error"], line_index, json.dumps(item))

            first_item = next_item()
            if first_item is None:
                res.close()
                return QueryMetadata(), [], iter(())

            metadata = QueryMetadata(
                values=first_item if isinstance(first_item, dict) else {"value": first_item}
            )

            columns: list[Any] = []
            buffered_row: Optional[Any] = None
            second_item = next_item()
            if second_item is not None:
                raise_if_stream_error(second_item)
                if isinstance(second_item, list):
                    columns = second_item
                elif isinstance(second_item, dict) and isinstance(second_item.get("columns"), list):
                    columns = second_item["columns"]
                else:
                    buffered_row = second_item

            def row_iter() -> Iterator[Any]:
                try:
                    if buffered_row is not None:
                        yield buffered_row
                    while True:
                        item = next_item()
                        if item is None:
                            break
                        raise_if_stream_error(item)
                        yield item
                except httpx.RequestError as e:
                    self._handle_error(e)
                finally:
                    res.close()

            return metadata, columns, row_iter()

        except httpx.RequestError as e:
            if res is not None:
                res.close()
            self._handle_error(e)
        except Exception:
            if res is not None:
                res.close()
            raise

    def query_all(self, request: QueryRequest) -> QueryResult:
        metadata, columns, iterator = self.query(request)
        rows = list(iterator)
        return QueryResult(metadata=metadata, columns=columns, rows=rows)

    def query_parquet(self, request: QueryRequest) -> bytes:
        payload = request.model_dump(exclude_none=True, by_alias=True)
        payload["format"] = "parquet"
        try:
            response = self._client.post(
                "/query", json=payload, headers={"Accept": "application/parquet"}
            )
            self._check_response(response)
            content_type = response.headers.get("content-type", "").split(";")[0].strip()
            if content_type != "application/parquet":
                raise ApiError(
                    f"Expected Parquet query results, received {content_type!r}",
                    response.status_code,
                )
            return response.content
        except httpx.RequestError as exc:
            self._handle_error(exc)
