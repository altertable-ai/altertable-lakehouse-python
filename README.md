# Altertable Lakehouse Python SDK

Official Python SDK for the Altertable Lakehouse API.

Requires Python 3.10 or later.

## Installation

```bash
pip install altertable-lakehouse
```

### Ibis

```bash
pip install 'altertable-lakehouse[ibis]'
```

```python
import ibis

con = ibis.altertable.connect(
    username="your_username", password="your_password",
    catalog="my_catalog", database="my_schema",
)
orders = con.table("orders")
totals = orders.group_by("customer_id").aggregate(total=orders.amount.sum())
print(totals.execute())
con.disconnect()
```

`database` means schema. Queries run remotely; results are buffered in memory.
Writes use the SDK directly. See the [runnable example](examples/ibis_queries.py).

### marimo

Use the Ibis connection with `mo.sql(query, engine=con)`. Try the
[notebook](examples/marimo_notebook.py) with `ALTERTABLE_USERNAME` and
`ALTERTABLE_PASSWORD` set:

```bash
pip install -e '.[ibis]' marimo
marimo edit examples/marimo_notebook.py
```

Use marimo's Datasources panel to add SQL cells for your own tables.

## Compute sizes

`3XL` is the largest supported compute size (128 threads). `4XL` is deprecated;
the server still accepts it and runs it as `3XL`. Existing requests keep their
wire value for compatibility. Prefer `3XL` for new requests.

## Usage

### Initialization

```python
from altertable_lakehouse import Client

client = Client(username="your_username", password="your_password")

# Disable TLS certificate verification for development only
client = Client(username="your_username", password="your_password", verify=False)

# The client is closed automatically
with Client(username="your_username", password="your_password") as client:
    ...
```

### Querying

```python
from altertable_lakehouse.models import QueryRequest

# Stream rows (good for large datasets)
req = QueryRequest(
    statement="SELECT * FROM my_table WHERE age >= $min_age",
    params={"min_age": 25},
)
metadata, columns, row_iterator = client.query(req)
print(metadata.values)
print(columns)
for row in row_iterator:
    print(row)

# Accumulate all rows in memory
result = client.query_all(req)
print(result.metadata.values)
print(result.columns)
print(result.rows)

# Optional source dialect and response representation
req = QueryRequest(statement="SELECT 1", dialect="postgres", format="jsonl")
```

### Append

```python
res = client.append(
    catalog="my_cat",
    schema="my_schema",
    table="my_table",
    data={"col1": "val1"},
    sync=False,
)
print(res.ok)

if res.task_id:
    task = client.get_task(res.task_id)
    print(task.status)
```

### Upsert

```python
with open("data.csv", "rb") as f:
    client.upsert(
        catalog="my_cat",
        schema="my_schema",
        table="my_table",
        primary_key="id",
        cursor_field="updated_at",
        content=f.read(),
        content_type="text/csv",
    )
```

Optional `cursor_field`: higher cursors win key collisions; ties keep existing rows.
Composite cursors compare left to right, with `NULL` lowest.

### Upload

```python
from altertable_lakehouse.models import UploadMode

with open("data.csv", "rb") as f:
    client.upload(
        catalog="my_cat",
        schema="my_schema",
        table="my_table",
        mode=UploadMode.CREATE_APPEND,
        content=f,
        content_type="text/csv",
    )
```

`UploadMode.CREATE_APPEND` creates the table when it is absent and appends when
it already exists.

### Validate Query

```python
from altertable_lakehouse.models import ValidateRequest

res = client.validate(ValidateRequest(statement="SELECT * FROM non_existent"))
print(res.valid)
print(res.connections_errors)
```

### Query Log & Cancellation

```python
# Get query status
log_res = client.get_query("query_uuid_here")
print(log_res.percentage, log_res.rows_processed, log_res.total_rows)
# These fields are None when no progress estimate is available.

# Cancel a query
cancel_res = client.cancel_query("query_uuid_here")
print(cancel_res.cancelled)
```

To poll a query's progress, call `client.get_query(query_id, live=True)`. It reads
running and recently finished queries only, so polling uses no compute. It raises an
`ApiError` with status 404 until the query starts; retry in your polling loop.

The legacy `session_id` cancellation argument is optional and forwarded only when
explicitly supplied for compatibility with older servers.

### Autocomplete

```python
from altertable_lakehouse.models import AutocompleteRequest

res = client.autocomplete(AutocompleteRequest(statement="SEL", max_suggestions=5))
print(res.statement)
print([suggestion.suggestion for suggestion in res.suggestions])
```
