#!/usr/bin/env bash
set -e

uv run mypy mimesis
# The package check uses generic.pyi instead of the implementation.
uv run mypy mimesis/providers/generic.py
uv run pytest --cov=mimesis --cov-report=xml --randomly-seed=$RANDOM
