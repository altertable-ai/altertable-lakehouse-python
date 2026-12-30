from typing import Any, Dict, List, Optional, Literal, Union
from enum import Enum
from pydantic import BaseModel, Field


class ComputeSize(str, Enum):
    XS = "XS"
    S = "S"
    M = "M"
    L = "L"
    XL = "XL"
    XXL = "2XL"
    XXXL = "3XL"
    # Deprecated: use XXXL (3XL, 128 threads); the server runs 4XL as 3XL.
    XXXXL = "4XL"
    AUTO = "AUTO"


class QueryFormat(str, Enum):
    DEFAULT = "default"
    CSV = "csv"
    JSONL = "jsonl"
    PARQUET = "parquet"


class UploadMode(str, Enum):
    CREATE = "create"
    APPEND = "append"
    CREATE_APPEND = "create_append"
    OVERWRITE = "overwrite"


class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class SessionKind(str, Enum):
    ARROW_FLIGHT_SQL = "ArrowFlightSQL"
    HTTP = "HTTP"
    POSTGRES = "Postgres"


AppendRequestSingle = Dict[str, Any]
AppendRequestBatch = List[Dict[str, Any]]
AppendRequest = Union[AppendRequestSingle, AppendRequestBatch]


class AppendResponse(BaseModel):
    ok: bool
    error_code: Optional[Literal["invalid-data", "incompatible-schema"]] = None
    error_message: Optional[str] = None
    task_id: Optional[str] = None


class TaskResponse(BaseModel):
    task_id: str
    status: TaskStatus


class QueryRequest(BaseModel):
    statement: str
    catalog: Optional[str] = None
    schema_: Optional[str] = Field(default=None, alias="schema")
    session_id: Optional[str] = None
    compute_size: Optional[ComputeSize] = None
    dialect: Optional[str] = None
    sanitize: Optional[bool] = None
    limit: Optional[int] = None
    offset: Optional[int] = None
    params: Optional[Union[Dict[str, Union[str, int, float, bool, None]], List[Union[str, int, float, bool, None]]]] = None
    timezone: Optional[str] = None
    ephemeral: Optional[bool] = None
    format: Optional[QueryFormat] = None
    visible: Optional[bool] = None
    requested_by: Optional[str] = None
    query_id: Optional[str] = None
    cache: Optional[bool] = None


class QueryLogResponse(BaseModel):
    uuid: str
    start_time: str
    end_time: Optional[str] = None
    duration_ms: Optional[int] = None
    query: str
    session_id: Optional[str] = None
    client_interface: SessionKind
    error: Optional[str] = None
    stats: Optional[Dict[str, Any]] = None
    percentage: Optional[float] = None
    rows_processed: Optional[int] = Field(default=None, ge=0)
    total_rows: Optional[int] = Field(default=None, ge=0)
    threads: Optional[int] = None
    fingerprint: Optional[int] = None
    session_catalog: Optional[str] = None
    session_schema: Optional[str] = None
    visible: bool
    requested_by: Optional[str] = None
    user_agent: Optional[str] = None


class CancelQueryResponse(BaseModel):
    cancelled: bool
    message: str


class ValidateRequest(BaseModel):
    statement: str
    catalog: Optional[str] = None
    schema_: Optional[str] = Field(default=None, alias="schema")
    session_id: Optional[str] = None


class ValidateResponse(BaseModel):
    valid: bool
    statement: str
    connections_errors: Any
    error: Optional[str] = None


class AutocompleteRequest(BaseModel):
    statement: str
    catalog: Optional[str] = None
    schema_: Optional[str] = Field(default=None, alias="schema")
    session_id: Optional[str] = None
    max_suggestions: Optional[int] = None


class AutocompleteSuggestion(BaseModel):
    suggestion: str
    suggestion_start: int
    suggestion_type: str
    suggestion_score: int
    extra_char: Optional[str] = None


class AutocompleteResponse(BaseModel):
    suggestions: List[AutocompleteSuggestion]
    statement: str
    connections_errors: Dict[str, Any]


class QueryMetadata(BaseModel):
    values: Dict[str, Any] = Field(default_factory=dict)


class QueryResult(BaseModel):
    metadata: QueryMetadata
    columns: List[Any] = Field(default_factory=list)
    rows: List[Any]
