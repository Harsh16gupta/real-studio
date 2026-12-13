export UV_PYTHON_INSTALL_DIR := $(CURDIR)/.tools/python
export UV_CACHE_DIR := $(CURDIR)/.uv-cache

.PHONY: setup check
setup:
	uv python install 3.12 --no-bin
	uv sync --locked --inexact

check: setup
	.venv/bin/ruff check src tests pyproject.toml
	.venv/bin/ruff format --check src tests
	.venv/bin/pytest -q

.PHONY: browser-check
browser-check: setup
	uv run --no-sync --with playwright==1.66.0 python tests/browser_journey.py
