.PHONY: up down logs ps test-manager

up:
	docker compose up --build -d

down:
	docker compose down --remove-orphans

logs:
	docker compose logs -f --tail=200

ps:
	docker compose ps

test-manager:
	docker compose run --rm manager pytest -q
