.PHONY: up-local up-staging recreate-db recreate-staging-db test seed-db seed-test seed-staging-db test-extremes sync-staging clean-orphans clean-orphans-staging seed-flux test-extremes-flux

up-local:
	@echo "Avvio ambiente LOCALE (DB Docker, Backend & Frontend su Host)..."
	docker compose up db -d
	@echo "Attesa che il DB sia pronto..."
	sleep 3
	bash -c "trap 'kill 0' SIGINT; \
		cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && uvicorn app.main:app --reload --port 8000 & \
		cd frontend && npm run dev & \
		wait"

up-staging:
	@echo "Avvio ambiente STAGING (Backend & Frontend su Host, DB su Neon)..."
	bash -c "trap 'kill 0' SIGINT; \
		cd backend && source .venv/bin/activate && set -a && source .env.staging && set +a && uvicorn app.main:app --reload --port 8000 & \
		cd frontend && npm run dev & \
		wait"

recreate-db:
	@echo "⚠️  Distruzione del database locale, del volume associato e degli upload..."
	docker compose down -v
	rm -rf backend/uploads/*
	touch backend/uploads/.gitkeep
	@echo "✅ Ambiente locale ripulito. Al prossimo avvio (make up-local), le tabelle verranno ricreate vuote!"

recreate-staging-db:
	@echo "⚠️  Attenzione: Questo cancellerà tutte le tabelle nel database remoto di STAGING (Neon)!"
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.staging && set +a && python scripts/reset_db.py"

test:
	@echo "🧪 Esecuzione dei test automatici..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && pytest"

seed-db:
	@echo "🌱 Esecuzione dello script di seeding sul database locale..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && python scripts/seed_fixtures.py --skip-ai"

seed-test:
	@echo "🌱 Esecuzione seeding di test (LIMIT=$(LIMIT))..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && python scripts/seed_fixtures.py --limit $(or $(LIMIT),5)"

seed-flux:
	@echo "🌱 Esecuzione seeding di test con Flux (LIMIT=$(LIMIT))..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && python scripts/seed_fixtures_flux.py --limit $(or $(LIMIT),5)"

test-extremes:
	@echo "🔥 Generazione 5 casi estremi agli antipodi..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && python scripts/seed_fixtures.py --test-extremes --overwrite-existing"

test-extremes-flux:
	@echo "🔥 Generazione 5 casi estremi agli antipodi con Flux..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.local && set +a && python scripts/seed_fixtures_flux.py --test-extremes --overwrite-existing"

seed-staging-db:
	@echo "🌱 Esecuzione dello script di seeding sul database di STAGING..."
	bash -c "cd backend && source .venv/bin/activate && set -a && source .env.staging && set +a && python scripts/seed_fixtures.py"

sync-staging:
	@echo "🔄 Sincronizzazione Database e Immagini: Locale -> Staging..."
	bash -c "cd backend && source .venv/bin/activate && python scripts/sync_to_staging.py"

clean-orphans:
	@echo "🧹 Pulizia immagini orfane (Ambiente LOCALE)..."
	bash -c "cd backend && source .venv/bin/activate && python scripts/clean_orphaned_images.py"

clean-orphans-staging:
	@echo "🧹 Pulizia immagini orfane (Ambiente STAGING)..."
	bash -c "cd backend && source .venv/bin/activate && python scripts/clean_orphaned_images.py --staging"
