#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
env_file=${SRA_ENV_FILE:-/etc/pli/sra.env}
expected_sha=${1:-}
if [[ ! -r $env_file ]]; then
    echo "Configuracao de producao ausente ou ilegivel: $env_file" >&2
    exit 1
fi

git fetch origin main
if [[ -n $expected_sha && $(git rev-parse origin/main) != "$expected_sha" ]]; then
    echo "O commit solicitado nao coincide com origin/main." >&2
    exit 1
fi
git merge --ff-only origin/main
if [[ $(git rev-parse HEAD) != $(git rev-parse origin/main) ]]; then
    echo "O checkout da VM diverge de origin/main." >&2
    exit 1
fi

# Confirma a conexao sem registrar a URL ou a senha. Nenhum banco vazio e criado.
docker compose -f compose.aws.yml build sra
docker compose -f compose.aws.yml run --rm --no-deps sra python -c '
import os
import psycopg2
from sqlalchemy.engine import make_url
from urllib.parse import urlsplit

try:
    public_url = urlsplit(os.environ["APP_BASE_URL"])
    if public_url.scheme != "https" or not public_url.hostname or public_url.path not in ("", "/"):
        raise ValueError("APP_BASE_URL deve ter a origem HTTPS do SRA")
    if os.environ.get("APP_ENV", "").lower() != "production":
        raise ValueError("APP_ENV deve ser production")
    url = make_url(os.environ["DATABASE_URL"])
    if not url.host or url.host.endswith(".render.com"):
        raise ValueError("Banco de producao deve estar migrado")
    with psycopg2.connect(
        dbname=url.database, user=url.username, password=url.password,
        host=url.host, port=url.port, connect_timeout=8, **url.query
    ) as connection, connection.cursor() as cursor:
        cursor.execute("SELECT to_regclass(%s)", ("users",))
        if cursor.fetchone()[0] is None:
            raise ValueError("Banco sem o esquema do SRA")
        cursor.execute("SELECT EXISTS (SELECT 1 FROM users)")
        if not cursor.fetchone()[0]:
            raise ValueError("Banco sem dados do SRA")
except Exception:
    raise SystemExit("Configuracao HTTPS incompleta ou banco de producao indisponivel, sem esquema ou sem dados.")
'
docker compose -f compose.aws.yml up -d --wait --wait-timeout 120 sra
curl -fsS http://127.0.0.1:8112/health
printf '\nSRA implantado no commit %s\n' "$(git rev-parse HEAD)"
