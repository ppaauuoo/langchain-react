.PHONY: help install dev run clean test lint format

help:
	@echo "Available commands:"
	@echo "  install     Install dependencies"
	@echo "  dev         Install development dependencies"
	@echo "  run         Run the FastAPI server"
	@echo "  clean       Clean cache and build files"
	@echo "  test        Run tests"
	@echo "  lint        Run linting"
	@echo "  format      Format code"

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements.txt
	pip install black isort flake8 pytest

run:
	python -m uvicorn meachat.main:app --reload --host 0.0.0.0 --port 8100

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .coverage

test:
	pytest

lint:
	flake8 meachat/

format:
	black meachat/
	isort meachat/

init-db:
	python -c "from meachat.main import initialize_vector_store; initialize_vector_store()"
