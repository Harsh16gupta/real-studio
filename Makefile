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
