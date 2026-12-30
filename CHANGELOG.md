# Changelog

All notable changes to this project will be documented in this file.

## Unreleased

### Added

* Close the Python client's connection pool explicitly or with a context manager.

### Breaking Changes

* Drop Python 3.9 support. Python 3.10 or later is required.

### Fixed

* Refresh patched development dependencies and pin Poetry 2.5.2 in CI.

* Preserve SDK HTTP errors and their response bodies for streamed queries instead of raising `httpx.ResponseNotRead`.

## [2.0.0](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v1.0.0...altertable-lakehouse-v2.0.0) (2026-12-30)


### ⚠ BREAKING CHANGES

* **deps:** Python 3.9 is no longer supported; Python 3.10 or later is required.

### Features

* **client:** expose HTTP connection pool cleanup ([#39](https://github.com/altertable-ai/altertable-lakehouse-python/issues/39)) ([8790e90](https://github.com/altertable-ai/altertable-lakehouse-python/commit/8790e90bc2dab204fb58c56b3cecf56ea8d4cb8b))


### Bug Fixes

* **deps:** refresh security dependencies and drop Python 3.9 ([#37](https://github.com/altertable-ai/altertable-lakehouse-python/issues/37)) ([e368d16](https://github.com/altertable-ai/altertable-lakehouse-python/commit/e368d166f779382662f3a11ec8c0e318e0163f21))

## [1.0.0](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.5.1...altertable-lakehouse-v1.0.0) (2026-11-06)


### ⚠ BREAKING CHANGES

* **api:** align lakehouse client with v0.13.0 ([#26](https://github.com/altertable-ai/altertable-lakehouse-python/issues/26))

### Features

* **api:** align lakehouse client with v0.13.0 ([#26](https://github.com/altertable-ai/altertable-lakehouse-python/issues/26)) ([9865f3c](https://github.com/altertable-ai/altertable-lakehouse-python/commit/9865f3c6653a0fd25cd1e4b9ff5682e29762ebe2))
* **query:** support bind parameters ([#31](https://github.com/altertable-ai/altertable-lakehouse-python/issues/31)) ([8d5faf3](https://github.com/altertable-ai/altertable-lakehouse-python/commit/8d5faf3080bfcc9c1cee4d014bfa7ea52f4f05a1))


### Bug Fixes

* **query:** read streamed HTTP error bodies before decoding ([#35](https://github.com/altertable-ai/altertable-lakehouse-python/issues/35)) ([8d20fca](https://github.com/altertable-ai/altertable-lakehouse-python/commit/8d20fcafb91b7bcc6ddc5ff0e7525bd1b6ed0813))

## [0.5.1](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.5.0...altertable-lakehouse-v0.5.1) (2026-10-05)


### Documentation

* **marimo:** add a reactive lakehouse notebook ([#29](https://github.com/altertable-ai/altertable-lakehouse-python/issues/29)) ([5e05bcf](https://github.com/altertable-ai/altertable-lakehouse-python/commit/5e05bcfaab8cb4df2719c0c6e4ab2fe98d7db2b7))

## [0.5.0](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.4.0...altertable-lakehouse-v0.5.0) (2026-10-05)


### Features

* add optional ibis integration ([#27](https://github.com/altertable-ai/altertable-lakehouse-python/issues/27)) ([4ef9002](https://github.com/altertable-ai/altertable-lakehouse-python/commit/4ef9002b42cd6d57afc0edf40359768375719810))

## [0.4.0](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.3.1...altertable-lakehouse-v0.4.0) (2026-07-24)


### Features

* **api:** add upload endpoint and align upsert ([#21](https://github.com/altertable-ai/altertable-lakehouse-python/issues/21)) ([969e54d](https://github.com/altertable-ai/altertable-lakehouse-python/commit/969e54deccdbcf20e1325a8106988cd5a0da09cf))


### Documentation

* sync community documents ([#19](https://github.com/altertable-ai/altertable-lakehouse-python/issues/19)) ([4a21043](https://github.com/altertable-ai/altertable-lakehouse-python/commit/4a21043496bec41fa6687e62f1d55a8c93f30bf3))

## [Unreleased]

### Added

* Support named and positional query bind values through `QueryRequest.params`.
* Add an optional Ibis backend with native Parquet results through `Client.query_parquet`.
* Add `Client.upload` with typed upload modes and support for file streams.
* Add query dialect and response-format options, including all v0.13 compute sizes.
* Add `create_append` uploads and cursor-aware upserts.
* Surface backend NDJSON query stream failures as typed `QueryError` exceptions.

### Fixed

* Continue requiring `primary_key` for upserts and omit the unsupported `mode` query parameter.

## [0.3.1](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.3.0...altertable-lakehouse-v0.3.1) (2026-06-30)


### Bug Fixes

* **api:** expose upsert API ([#14](https://github.com/altertable-ai/altertable-lakehouse-python/issues/14)) ([ae07019](https://github.com/altertable-ai/altertable-lakehouse-python/commit/ae07019c6ba11c06f14fab0b6b327f2ea2bdcb6f))

## [0.3.0](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.2.0...altertable-lakehouse-v0.3.0) (2026-05-27)


### Features

* **client:** allow configuring TLS verification ([#8](https://github.com/altertable-ai/altertable-lakehouse-python/issues/8)) ([0356ca3](https://github.com/altertable-ai/altertable-lakehouse-python/commit/0356ca3df0268f0b07d78fa2d14e44079850a13e)), closes [#7](https://github.com/altertable-ai/altertable-lakehouse-python/issues/7)

## [0.2.0](https://github.com/altertable-ai/altertable-lakehouse-python/compare/altertable-lakehouse-v0.1.0...altertable-lakehouse-v0.2.0) (2026-03-09)


### Features

* implement altertable-lakehouse SDK based on v0.9.0 specs ([#2](https://github.com/altertable-ai/altertable-lakehouse-python/issues/2)) ([ee85ba3](https://github.com/altertable-ai/altertable-lakehouse-python/commit/ee85ba323f0709f2192217455fbda4635acd5159))

## [0.1.0] - 2026-03-09
### Added
- Initial release of the Python SDK for the Altertable Lakehouse API.
- Implemented `append`, `upsert`, `query`, `query_all`, `validate`, `get_query`, and `cancel_query` methods.
- Full typing support with `pydantic` models.
