#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/common.sh"

if [[ ! -f odoo.conf ]] || ! grep -Eq '^[[:space:]]*admin_passwd[[:space:]]*=[[:space:]]*[^[:space:]#;]' odoo.conf; then
    echo "Set admin_passwd in deploy/$target/odoo.conf before starting." >&2
    exit 1
fi

"${compose[@]}" config --quiet
exec "${compose[@]}" up -d
