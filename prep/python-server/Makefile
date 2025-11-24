# Makefile for Library Management System
# Provides convenient commands for common tasks

.PHONY: help install dev run test lint format clean docker-up docker-down migrate init

# Default target
help:
	@echo "Library Management System - Available Commands"
	@echo "=============================================="
	@echo "install      - Install dependencies with UV"
	@echo "dev          - Install with dev dependencies"
	@echo "run          - Run development server"
	@echo "test         - Run tests with coverage"
	@echo "lint         - Run linters (ruff, mypy)"
	@echo "format       - Format code with black"
	@echo "migrate      - Create new migration"
	@echo "upgrade      - Apply migrations"
	@echo "init         - Initialize database with sample data"
	@echo "docker-up    - Start Docker containers"
	@echo "docker-down  - Stop Docker containers"
	@echo "clean        - Remove cache and build files"

# Install dependencies
install:
	uv sync

# Install with dev dependencies
dev:
	uv sync --dev

# Run development server
run:
	uv run uvicorn app.main:app --reload

# Run tests
test:
	uv run pytest --cov=app --cov-report=html --cov-report=term

# Run linters
lint:
	uv run ruff check app/
	uv run mypy app/

# Format code
format:
	uv run black app/
	uv run ruff check --fix app/

# Create new migration
migrate:
	@read -p "Enter migration message: " msg; \
	uv run alembic revision --autogenerate -m "$$msg"

# Apply migrations
upgrade:
	uv run alembic upgrade head

# Initialize database
init:
	uv run python scripts/init_db.py

# Start Docker containers
docker-up:
	docker-compose up -d

# Stop Docker containers
docker-down:
	docker-compose down

# Clean cache and build files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
