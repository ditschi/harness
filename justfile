# harness developer commands. Agents run `just check` before every push.

set shell := ["bash", "-euo", "pipefail", "-c"]

default:
    @just --list

# Format code in place
fmt:
    uv run ruff format .
    uv run ruff check --fix .

# Format check and lint (no changes)
lint:
    uv run ruff format --check .
    uv run ruff check .

# Run the test suite and write a JUnit report to build/junit.xml
test *args:
    mkdir -p build
    uv run pytest --junitxml=build/junit.xml {{args}}

# Gate spec_trace on this repo's own specs
trace *args:
    uv run harness trace check {{args}}

# Full gate: lint + tests + spec_trace
check: lint test trace
