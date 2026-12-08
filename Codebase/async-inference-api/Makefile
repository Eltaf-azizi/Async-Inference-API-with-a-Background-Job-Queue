.PHONY: help up down build logs ps test lint fmt loadtest smoke clean

help:
	@echo "Targets: up down build logs ps test lint fmt loadtest smoke clean"

up:
	docker compose up -d --build

down:
	docker compose down -v

build:
	docker compose build

logs:
	docker compose logs -f

ps:
	docker compose ps

test:
	pytest -v --cov=api --cov=worker --cov-report=term-missing

lint:
	ruff check .
	mypy api worker --ignore-missing-imports || true

fmt:
	ruff format .
	ruff check --fix .

loadtest:
	python scripts/load_test.py --concurrency 50

smoke:
	bash scripts/smoke_test.sh

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .ruff_cache -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	rm -rf .coverage htmlcov coverage.xml