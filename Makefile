.PHONY: install test check

install:
	uv sync --locked

test:
	uv run --locked pytest

check:
	uv run --no-sync python -m compileall -q acaa_sicue
