#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"
exec docker compose -f docker-compose.yml down
