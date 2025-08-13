# Fleet Predictive Maintenance Platform
# Makefile for development and deployment

.PHONY: help setup dev test build deploy clean

# Default target
help:
	@echo "Fleet Predictive Maintenance Platform - Development Commands"
	@echo "============================================================"
	@echo "setup          - Install dependencies and setup environment"
	@echo "dev            - Start development environment"
	@echo "test           - Run all tests"
	@echo "build          - Build Docker images"
	@echo "deploy         - Deploy to AWS"
	@echo "clean          - Clean up containers and volumes"
	@echo "lint           - Run code linting"
	@echo "format         - Format code"
	@echo "docs           - Generate documentation"

# Environment setup
setup:
	@echo "🚀 Setting up development environment..."
	@python -m pip install --upgrade pip
	@pip install -r backend/requirements.txt
	@python scripts/download_dataset.py
	@echo "✅ Setup complete!"

# Development
dev:
	@echo "🔄 Starting development environment..."
	@cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Testing
test:
	@echo "🧪 Running tests..."
	@cd backend && pytest tests/ -v --cov=.

# Docker build
build:
	@echo "🏗️ Building Docker images..."
	@docker-compose build

# AWS deployment
deploy:
	@echo "🚀 Deploying to AWS..."
	@cd infrastructure && terraform init && terraform apply -auto-approve

# Cleanup
clean:
	@echo "🧹 Cleaning up..."
	@docker-compose down -v
	@docker system prune -f

# Code quality
lint:
	@echo "🔍 Running linting..."
	@cd backend && flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	@cd backend && black --check .

format:
	@echo "✨ Formatting code..."
	@cd backend && black .
	@cd backend && isort .

# Documentation
docs:
	@echo "📚 Generating documentation..."
	@cd backend && sphinx-build -b html docs/source docs/build

# Database operations
db-init:
	@echo "🗄️ Initializing database..."
	@cd backend && python -c "from database.connection import create_tables; create_tables()"

db-reset:
	@echo "🔄 Resetting database..."
	@cd backend && python -c "from database.connection import drop_tables, create_tables; drop_tables(); create_tables()"

# Quick start
quick-start: setup dev
	@echo "✅ Ready to go! Visit http://localhost:8000/docs"
