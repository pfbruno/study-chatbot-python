"""Apply versioned SQL migrations atomically over a direct PostgreSQL connection."""
from hashlib import sha256
from pathlib import Path
import re

from app.db_config import migration_url

MIGRATIONS_DIR = Path(__file__).resolve().parents[1] / "migrations"
LOCK_ID = 612150001


def load_migrations(directory: Path = MIGRATIONS_DIR) -> list[tuple[str, str, str]]:
    migrations = []
    versions = set()
    for path in sorted(directory.glob("*.sql")):
        match = re.fullmatch(r"(\d{4})_[a-z0-9_]+\.sql", path.name)
        if not match or match[1] in versions:
            raise RuntimeError(f"Nome ou versão de migração inválida: {path.name}")
        versions.add(match[1])
        raw = path.read_bytes()
        migrations.append((path.name, sha256(raw).hexdigest(), raw.decode("utf-8")))
    if not migrations:
        raise RuntimeError("Nenhuma migração SQL encontrada.")
    return migrations


def apply_migrations(conn, migrations: list[tuple[str, str, str]]) -> list[str]:
    """Run once per deployment; the caller supplies a non-autocommit connection."""
    if conn.autocommit:
        raise RuntimeError("Migrações exigem uma conexão transacional.")
    applied_now = []
    with conn.transaction():
        with conn.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_ID,))
            cursor.execute("""CREATE TABLE IF NOT EXISTS schema_migrations (
                filename TEXT PRIMARY KEY,
                checksum TEXT NOT NULL,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            cursor.execute("SELECT filename, checksum FROM schema_migrations ORDER BY filename")
            applied = dict(cursor.fetchall())
            expected = {name: checksum for name, checksum, _ in migrations}
            for name, checksum in applied.items():
                if expected.get(name) != checksum:
                    raise RuntimeError(f"Migração aplicada ausente ou alterada: {name}")
            names = [name for name, _, _ in migrations]
            if set(applied) != set(names[:len(applied)]):
                raise RuntimeError("Histórico de migrações fora de ordem.")
            for name, checksum, sql in migrations:
                if name in applied:
                    continue
                cursor.execute(sql, prepare=False)
                cursor.execute("INSERT INTO schema_migrations (filename, checksum) VALUES (%s, %s)", (name, checksum))
                applied_now.append(name)
    return applied_now


def main() -> None:
    import psycopg

    migrations = load_migrations()
    with psycopg.connect(migration_url(), connect_timeout=15) as conn:
        applied = apply_migrations(conn, migrations)
    print(f"Migrações aplicadas: {len(applied)}")


if __name__ == "__main__":
    main()
