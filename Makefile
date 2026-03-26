SHELL := /bin/bash

.PHONY: up down restart logs verify test-app reset-faults drill-latency drill-errors drill-readiness

up:
	docker compose up -d --build

down:
	docker compose down

restart:
	docker compose restart

logs:
	docker compose logs -f

test-app:
	docker run --rm -v "$(CURDIR)/app:/app" -w /app python:3.12-slim sh -lc "pip install --quiet --disable-pip-version-check --retries 10 --default-timeout 60 -r requirements-dev.txt && pytest -q && ruff check ."

verify:
	./scripts/verify.sh

reset-faults:
	./scripts/reset-faults.sh

drill-latency:
	./scripts/drill-latency.sh 900

drill-errors:
	./scripts/drill-error-rate.sh 0.30

drill-readiness:
	./scripts/drill-readiness.sh
