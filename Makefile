.PHONY: help install install-dev test test-cov lint format clean build check publish all

help:  ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install the package in development mode
	pip install -e .

install-dev:  ## Install the package with development dependencies
	pip install -e ".[dev]"

test:  ## Run tests
	pytest tests/ -v

test-cov:  ## Run tests with coverage
	pytest tests/ -v --cov=nataly --cov-report=html --cov-report=term-missing

lint:  ## Run linting and type checks
	flake8 nataly/ tests/ --max-line-length=100 --extend-ignore=E203
	mypy nataly/
	black --check nataly/ tests/

format:  ## Format code with black
	black nataly/ tests/

clean:  ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

build:  ## Build the package
	python -m build

check:  ## Check built distributions for common issues
	twine check dist/*

publish:  ## Publish to PyPI (requires twine)
	twine upload dist/*

all: clean install-dev format lint test  ## Run all checks: clean, install, format, lint, test
