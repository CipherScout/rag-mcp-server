# B2N.ai Agents Platform - Just Command Runner
# Cross-platform command runner for development tasks
# https://just.systems/man/en/

# Default shell - adjust for Windows PowerShell if needed
# set shell := ["powershell.exe", "-c"] # Windows PowerShell
set shell := ["bash", "-c"] # Unix/macOS

@default:
    just --list

# Backend commands ----------------------------------------------------------

build-server:
    cd server && uv build

run-server:
    cd server && uv run python app.py

test-server:
    cd server && uv run pytest

# Frontend commands ---------------------------------------------------------

install-frontend:
    cd frontend && pnpm install --frozen-lockfile

install-server:
    cd server && uv sync 

build-frontend:
    cd frontend && pnpm run build

run-frontend:
    cd frontend && pnpm run dev

test-frontend:
    cd frontend && pnpm run test:unit

# Alembic convenience ------------------------------------------------------

alembic-up:
    cd server && uv run alembic upgrade head

alembic-down:
    cd server && uv run alembic downgrade -1

alembic-history:
    cd server && uv run alembic history

alembic-current:
    cd server && uv run alembic current

alembic-revision message:
    cd server && uv run alembic revision -m "{{message}}"

# Docker convenience --------------------------------------------------------

compose-up:
    docker compose up --build

compose-down:
    docker compose down

docker-up:
    docker compose up -d

docker-down:
    docker compose down

docker-logs:
    docker compose logs -f

docker-reset:
    docker compose down -v
