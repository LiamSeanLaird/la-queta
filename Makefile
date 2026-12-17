# La Queta - common local commands (conda env `la-queta` should be active).
# On the production VM, prefer: make deploy

.PHONY: run test seed migrate upgrade deploy

PORT ?= 5001

# LA_QUETA_DEV_TOOLS=1 adds the Debug toggle (app/routes/dev.py); never set it in production.
run:
	LA_QUETA_DEV_TOOLS=1 poetry run python -m flask --app wsgi run -p $(PORT)

test:
	poetry run python -m pytest -q

seed:
	poetry run python scripts/seed.py

migrate:
	poetry run python -m flask --app wsgi db migrate

upgrade:
	poetry run python -m flask --app wsgi db upgrade

# Production VM only: pull → install → backup → migrate → seed → restart → health
deploy:
	./scripts/deploy.sh
