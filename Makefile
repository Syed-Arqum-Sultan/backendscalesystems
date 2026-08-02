.PHONY: up up-full down logs ps health redis-cli db-shell rabbitmq-ui

up:
	docker compose up --build -d

up-full:
	docker compose --profile full up --build -d

down:
	docker compose down

down-v:
	docker compose down -v

logs:
	docker compose logs -f

ps:
	docker compose ps

health:
	curl -sf http://127.0.0.1:8000/health/ && echo

redis-cli:
	docker compose exec redis redis-cli

db-shell:
	docker compose exec db psql -U scaleeats -d scaleeats

rabbitmq-ui:
	@echo "Open http://localhost:15672 (guest / guest)"
