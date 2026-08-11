.PHONY: help install install-dev test run docker-up docker-down docker-build migrate lint fmt

help: ## Muestra esta ayuda
	@echo "EduCore ERP - comandos disponibles:"
	@echo "  make install      Instala dependencias de producción"
	@echo "  make install-dev  Instala producción + desarrollo (pytest, httpx)"
	@echo "  make test         Ejecuta las pruebas (pytest)"
	@echo "  make run          Levanta la API en :8000 (modo desarrollo)"
	@echo "  make docker-up    Construye y levanta la pila completa (Docker)"
	@echo "  make docker-down  Detiene la pila de Docker"
	@echo "  make migrate      Aplica migraciones Alembic en el contenedor"
	@echo "  make lint         Revisa estilo con ruff (si está instalado)"

install: ## Dependencias de producción
	pip install -r backend/requirements.txt

install-dev: ## Dependencias de desarrollo
	pip install -r backend/requirements.txt -r backend/requirements-dev.txt

test: ## Pruebas
	cd backend && pytest -q

run: ## API en modo desarrollo
	cd backend && uvicorn app.main:app --reload --port 8000

docker-up: ## Levanta la pila completa
	docker compose up --build -d

docker-down: ## Detiene la pila
	docker compose down

docker-build: ## Solo construye las imágenes
	docker compose build

migrate: ## Migraciones Alembic en el backend
	docker compose exec backend alembic upgrade head

lint: ## Lint con ruff
	cd backend && ruff check . || true

fmt: ## Formato con ruff
	cd backend && ruff format . || true
