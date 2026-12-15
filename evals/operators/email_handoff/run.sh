#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 4 ]]; then
    echo "Usage: bash run.sh INFRA_CHECKOUT PROMPTS.json OUTPUT.jsonl compact|pilot" >&2
    exit 2
fi
suite_dir="$(cd "$(dirname "$0")" && pwd)"
prompts="$(realpath "$2")"
output="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
case "$4" in
    compact) export KISMET_MCP_EMAIL_DRAFT_PILOT=false ;;
    pilot) export KISMET_MCP_EMAIL_DRAFT_PILOT=true ;;
    *) exit 2 ;;
esac
cd "$1/api/hotels-api-ts"
if [[ -n "${KISMET_EVAL_PG_SOCKET:-}" ]]; then
    # A shared local test cluster can host a fresh database per trial on small Macs.
    [[ "$KISMET_EVAL_PG_SOCKET" == /* && -d "$KISMET_EVAL_PG_SOCKET" ]] || exit 2
    port="${KISMET_EVAL_PG_PORT:-5432}"
    user="${KISMET_EVAL_PG_USER:-$(id -un)}"
    database="kismet_operator_draft_test_$(python3 -c 'import secrets; print(secrets.token_hex(6))')"
    pg_args=(-h "$KISMET_EVAL_PG_SOCKET" -p "$port" -U "$user")
    createdb "${pg_args[@]}" "$database"
    trap 'dropdb "${pg_args[@]}" "$database"' EXIT
    EPHEMERAL_PSQL_URL="$(python3 - "$user" "$port" "$database" "$KISMET_EVAL_PG_SOCKET" <<'PYURL'
import sys
from urllib.parse import quote, urlencode
user, port, database, socket = sys.argv[1:]
print(f"postgresql://{quote(user,safe='')}@localhost:{int(port)}/{database}?{urlencode({'host':socket})}")
PYURL
)"
    export EPHEMERAL_PSQL_URL
else
    source scripts/lib/ephemeral-postgres.sh
    start_ephemeral_postgres 0 kismet_operator_draft_test
fi
export DATABASE_URL="$EPHEMERAL_PSQL_URL" LOG_LEVEL=silent FRONTEND_URL=https://fixture.invalid
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -q -c 'CREATE TABLE collections (id uuid PRIMARY KEY, slug text UNIQUE, name text, is_deleted boolean DEFAULT false)'
node_modules/.bin/prisma migrate diff --from-empty --to-schema-datamodel prisma/schema.prisma --script |
 awk '/^CREATE TYPE / {print}
      /^CREATE TABLE "(audiences|email_templates|email_campaigns|collection_user_mcp_tool_settings|boosts|email_campaign_sends|email_campaign_landings)"/ {table=1}
      table {print}
      /^\);/ {table=0}' |
 psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -q
python3 "$suite_dir/run_pg.py" "$prompts" "$output"
