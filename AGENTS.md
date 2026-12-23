# Project Guidelines

## Priorities

- **Stay within scope.** Solve only the requested problem. Preserve unrelated
  behavior, keep tests focused, and remove unnecessary changes. Fix unrelated
  issues only when they block the requested work. Never edit during read-only
  reviews or diagnoses.
- **Favor simplicity and maintainability.** Write readable, well-structured
  code. Reuse existing functionality and avoid unnecessary abstractions,
  overengineering, and speculative features.
- **Suggest follow-ups in chat.** For unrelated, non-blocking issues, propose
  separate PRs or tickets in chat. Do not implement or open them unless asked.

## Project Shape

- This is a Python package for the Linode Metadata Service. Runtime code lives in [linode_metadata](linode_metadata), unit tests in [test/unit](test/unit), Linode-backed integration tests in [test/integration](test/integration), and Sphinx docs in [docs](docs).
- Use [README.md](README.md) for installation, usage, and end-to-end testing details; use [CONTRIBUTING.md](CONTRIBUTING.md) for contribution expectations.
- Treat `build/`, `docs/_build/`, and `linode_metadata.egg-info/` as generated artifacts unless the task explicitly concerns packaging output.

## Architecture

- [linode_metadata/metadata_client.py](linode_metadata/metadata_client.py) owns the sync and async clients, shared HTTP request preparation, token generation/refresh, response parsing, and metadata endpoint methods. Keep `MetadataClient` and `AsyncMetadataClient` behavior in sync when changing client semantics.
- [linode_metadata/watcher.py](linode_metadata/watcher.py) mirrors sync generators and async generators for polling metadata. Watchers yield immediately, then only when `dataclasses.asdict()` differs from the previous response.
- [linode_metadata/objects](linode_metadata/objects) contains lightweight dataclass response wrappers. Classes usually inherit `ResponseBase` with `@dataclass(init=False)`; use `field(metadata={"json": "service_key"})` when the service key differs from the Python attribute.
- Public imports are re-exported from [linode_metadata/__init__.py](linode_metadata/__init__.py); update it only when the public surface changes.

## Build And Test

- Install dev dependencies with `make dev-install`; this also regenerates [linode_metadata/version.py](linode_metadata/version.py) through the `create-version` target.
- `make format` rewrites the package and tests with Black, isort, and autoflake. Check for unrelated edits first; format only touched files when needed.
- Run fast local checks with `make unit-test` and `make lint`.
- Run `make build` for packaging checks. See [pyproject.toml](pyproject.toml) for supported Python versions and formatter settings.

## Live Integration Tests

- Run only when requested. `make int-test-local` and `make test-local` require the Metadata Service from inside a Linode; they do not provision a runner.
- `make int-test` and `make test` use [Ansible](hack/run-int-test.yml) with `LINODE_TOKEN` and an SSH public key to provision or reuse a billable Linode.
- Before every remote run, check the cached runner ID, confirm ownership and permission to reuse any existing instance, and review which files will be copied. The playbook installs packages, syncs files, and writes a temporary token even when cleanup is off.
- The [Makefile](Makefile) does not enable cleanup by default. Use `make int-test CLEANUP_TEST_LINODE_INSTANCE=true` only with separate approval to delete the runner. Verify temporary token removal and instance cleanup, and report any retained resources.

## Coding Conventions

- Preserve sync/async parity: new client endpoints, token behavior, errors, and watcher changes normally need both synchronous and asynchronous implementations plus matching tests.
- Prefer existing `ResponseBase` population behavior for new response objects instead of hand-parsing JSON. Add focused unit tests under [test/unit/objects](test/unit/objects) for object mapping changes.
- Keep request behavior centralized in `BaseMetadataClient` helpers where practical so headers, user agent, timeouts, error handling, and debug logging stay consistent.
- Update Sphinx `.rst` files under [docs/linode_metadata](docs/linode_metadata) when public classes, methods, or response objects change.

## Test Notes

- Unit tests use pytest and mostly validate response object mapping without network access.
- [Fixture setup](test/integration/conftest.py) does not retry. Use [429 retry helpers](test/integration/helpers.py) for direct calls and the [first watcher read](test/integration/test_watcher.py). Create a fresh iterator for each first-read attempt only; restarting it on later reads resets change detection.

## Maintaining This File

If guidance is or becomes stale, report the evidence and propose a correction. Edit this file only with explicit user approval.
