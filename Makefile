.PHONY: help build up down logs shell-web shell-worker shell-db seed test clean

help:
	@echo "AI Oral Twin - Available Commands"
	@echo "=================================="
	@echo "make build       - Build Docker images"
	@echo "make up          - Start all services"
	@echo "make down        - Stop all services"
	@echo "make logs        - View logs (all services)"
	@echo "make shell-web   - Open shell in web container"
	@echo "make shell-worker - Open shell in worker container"
	@echo "make shell-db    - Open PostgreSQL shell"
	@echo "make seed        - Seed database with test data"
	@echo "make test        - Run test workflow"
	@echo "make clean       - Stop and remove all containers and volumes"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services starting..."
	@echo "API: http://localhost:8000"
	@echo "Docs: http://localhost:8000/docs"

down:
	docker-compose down

logs:
	docker-compose logs -f

shell-web:
	docker-compose exec web /bin/bash

shell-worker:
	docker-compose exec worker /bin/bash

shell-db:
	docker-compose exec db psql -U postgres -d ai_oral_twin

seed:
	docker-compose exec web python seed_data.py

test:
	./test_workflow.sh

clean:
	docker-compose down -v
	@echo "All containers and volumes removed"
