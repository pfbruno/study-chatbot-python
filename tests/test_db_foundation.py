import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from app.db_config import database_url, migration_url
from app.migrate import apply_migrations, load_migrations


class DatabaseConfigTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_url(self):
        with self.assertRaises(RuntimeError):
            database_url()

    @patch.dict(os.environ, {"DATABASE_URL": "postgresql://example-pooler.test/db"}, clear=True)
    def test_pooled_url_requires_direct_for_migration(self):
        self.assertIn("-pooler", database_url())
        with self.assertRaises(RuntimeError):
            migration_url()

    @patch.dict(os.environ, {"DATABASE_URL": "postgresql://example-pooler.test/db", "DATABASE_URL_UNPOOLED": "postgresql://example.test/db"}, clear=True)
    def test_migration_prefers_direct(self):
        self.assertEqual(migration_url(), "postgresql://example.test/db")

    @patch.dict(os.environ, {"DATABASE_URL": "postgresql://example.test/db"}, clear=True)
    def test_direct_fallback(self):
        self.assertEqual(migration_url(), database_url())

    @patch.dict(os.environ, {"DATABASE_URL": "invalid-secret-value"}, clear=True)
    def test_errors_do_not_expose_url(self):
        with self.assertRaises(RuntimeError) as error:
            database_url()
        self.assertNotIn("invalid-secret-value", str(error.exception))


class MigrationTests(unittest.TestCase):
    def test_load_sorted_and_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "0002_next.sql").write_text("SELECT 2;")
            (root / "0001_first.sql").write_text("SELECT 1;")
            migrations = load_migrations(root)
            self.assertEqual([m[0] for m in migrations], ["0001_first.sql", "0002_next.sql"])
            self.assertEqual(len(migrations[0][1]), 64)

    def test_duplicate_version_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("0001_first.sql", "0001_duplicate.sql"):
                (root / name).write_text("SELECT 1;")
            with self.assertRaises(RuntimeError):
                load_migrations(root)

    def connection(self, rows):
        conn = MagicMock()
        conn.autocommit = False
        cursor = conn.cursor.return_value.__enter__.return_value
        cursor.fetchall.return_value = rows
        return conn, cursor

    def test_pending_migration_is_applied(self):
        conn, cursor = self.connection([])
        self.assertEqual(apply_migrations(conn, [("0001_first.sql", "a", "SELECT 1;")]), ["0001_first.sql"])
        cursor.execute.assert_any_call("SELECT 1;", prepare=False)
        cursor.execute.assert_any_call("INSERT INTO schema_migrations (filename, checksum) VALUES (%s, %s)", ("0001_first.sql", "a"))

    def test_applied_migration_is_skipped(self):
        conn, cursor = self.connection([("0001_first.sql", "a")])
        self.assertEqual(apply_migrations(conn, [("0001_first.sql", "a", "SELECT 1;")]), [])
        self.assertEqual(cursor.execute.call_count, 3)

    def test_changed_checksum_rejected(self):
        conn, cursor = self.connection([("0001_first.sql", "old")])
        with self.assertRaises(RuntimeError):
            apply_migrations(conn, [("0001_first.sql", "new", "SELECT 1;")])
        self.assertEqual(cursor.execute.call_count, 3)

    def test_out_of_order_history_rejected(self):
        conn, _ = self.connection([("0002_next.sql", "b")])
        with self.assertRaises(RuntimeError):
            apply_migrations(conn, [("0001_first.sql", "a", "SELECT 1;"), ("0002_next.sql", "b", "SELECT 2;")])

    def test_autocommit_rejected(self):
        conn, _ = self.connection([])
        conn.autocommit = True
        with self.assertRaises(RuntimeError):
            apply_migrations(conn, [])
