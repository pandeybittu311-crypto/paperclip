.PHONY: test build run e2e clean

test:            ## backend test suite (pytest)
	cd backend && .venv/bin/python -m pytest

build:           ## production frontend build
	cd frontend && npx next build

run:             ## start backend + frontend for local dev
	./scripts/dev.sh

clean:
	rm -f backend/*.db backend/test_mahadev.db
