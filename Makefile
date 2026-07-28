.PHONY: setup test lint format typecheck docs clean

setup:
	conda env create -f environment.yml || conda env update -f environment.yml --prune

test:
	pytest

lint:
	ruff check src tests
	black --check src tests

format:
	ruff check --fix src tests
	black src tests

typecheck:
	mypy src

docs:
	@echo "Technical docs live under docs/ and reports/ as Markdown; no build step yet."

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage build dist *.egg-info
