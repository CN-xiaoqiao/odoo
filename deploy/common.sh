#!/usr/bin/env bash
# Sourced by start.sh, stop.sh and ps.sh.
target=${1-dev}
if (( $# > 1 )) || [[ "$target" != dev && "$target" != prod ]]; then
    echo "Usage: $0 [dev|prod]" >&2
    exit 2
fi
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/$target"

if [[ ! -f .env ]]; then
    echo "Copy deploy/$target/.env.example to .env and set POSTGRES_PASSWORD." >&2
    exit 1
fi

# Keep a password exported for another environment from overriding this .env.
unset POSTGRES_PASSWORD ODOO_BIND_IP COMPOSE_PROJECT_NAME
compose=(docker compose --env-file .env -f docker-compose.yml)
