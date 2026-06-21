# Astro-LLM — convenience targets.  Backend uses uv + a local venv.
.DEFAULT_GOAL := help
VENV := backend/.venv
PY := $(VENV)/bin/python

.PHONY: help install install-frontend seed dev-backend dev-frontend test build \
        docker up down clean lint

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	 awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

install: ## Create backend venv (uv) + install backend & frontend deps
	cd backend && uv venv .venv && uv pip install -e ".[dev]"
	cd frontend && npm install

install-frontend: ## Install frontend deps only
	cd frontend && npm install

seed: ## Generate committed seed data by probing live models (needs keys in .env)
	cd backend && $(abspath $(PY)) -m app.storage.seed

dev-backend: ## Run the API with autoreload on :8000
	cd backend && $(abspath $(PY)) -m uvicorn app.main:app --reload --port 8000

dev-frontend: ## Run the Vite dev server on :5173 (proxies /api -> :8000)
	cd frontend && npm run dev

test: ## Run the backend test suite
	cd backend && $(abspath $(PY)) -m pytest -q

lint: ## Ruff + tsc checks
	cd backend && $(abspath $(VENV))/bin/ruff check app tests
	cd frontend && npm run typecheck

build: ## Build the frontend into frontend/dist (served by FastAPI in prod)
	cd frontend && npm run build

mcp: ## Run the MCP server over stdio
	cd backend && $(abspath $(PY)) -m app.mcp_server

docker: ## Build the production Docker image
	docker build -t astro-llm:latest .

up: ## docker compose up (build + run on :8000)
	docker compose up --build

down: ## docker compose down
	docker compose down

clean: ## Remove build artifacts & caches
	rm -rf frontend/dist frontend/node_modules backend/.venv
	find backend -name __pycache__ -type d -prune -exec rm -rf {} +
