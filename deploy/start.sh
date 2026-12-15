#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"

if [ ! -f config/odoo.conf ] || ! grep -Eq '^[[:space:]]*admin_passwd[[:space:]]*=[[:space:]]*[^[:space:]]+' config/odoo.conf || grep -q 'CHANGE_ME' config/odoo.conf; then
    echo 'Set admin_passwd in deploy/config/odoo.conf first. See deploy/README.md.' >&2
    exit 1
fi

exec docker compose -f docker-compose.yml up -d
