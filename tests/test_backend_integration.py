"""Opt-in integration tests against a disposable local PostgreSQL database."""
import os
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4


@unittest.skipUnless(os.getenv("RUN_DB_INTEGRATION") == "1", "Requires disposable PostgreSQL")
class BackendIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Prevent accidentally running account creation or migrations on real user data.
        for name in ("DATABASE_URL", "DATABASE_URL_UNPOOLED"):
            parsed = urlsplit(os.environ[name])
            if parsed.hostname not in {"localhost", "127.0.0.1"} or parsed.path != "/minhaprovacao_test":
                raise RuntimeError("Integration tests require a local disposable database.")
        from fastapi.testclient import TestClient
        from app.api import app

        cls.client = cls.enterClassContext(TestClient(app))

    def test_database_ready(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        self.assertEqual(self.client.get("/ready").json(), {"status": "ready"})
        with patch("app.api.connect", side_effect=RuntimeError("private database URL")):
            response = self.client.get("/ready")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("private database URL", response.text)

    def test_migration_registry(self):
        import psycopg
        from app.db_config import migration_url
        from app.migrate import apply_migrations, load_migrations

        with psycopg.connect(migration_url()) as conn:
            self.assertEqual(apply_migrations(conn, load_migrations()), [])
            with conn.cursor() as cursor:
                cursor.execute("SELECT filename, checksum FROM schema_migrations ORDER BY filename")
                self.assertEqual(cursor.fetchall(), [(name, checksum) for name, checksum, _ in load_migrations()])

    def test_authentication_lifecycle(self):
        from app.database import get_user_auth_by_email

        email = f"student-{uuid4().hex}@example.com"
        password = "Local-test-password-42!"
        credentials = {"email": email, "password": password}
        with patch("app.api.send_verification_email", return_value=True) as verify_mail, patch("app.api.send_welcome_email", return_value=True):
            response = self.client.post("/auth/register", json={"name": "Test Student", **credentials})
            self.assertEqual(response.status_code, 200, response.text)
            user = response.json()["user"]
            self.assertEqual(user["email"], email)
            self.assertFalse(user["email_verified"])
            self.assertNotIn("password_hash", user)
            self.assertEqual(self.client.post("/auth/register", json={"name": "Duplicate", **credentials}).status_code, 409)
            self.assertEqual(self.client.post("/auth/login", json=credentials).status_code, 403)
            verify_mail.assert_called_once()
            verification_url = verify_mail.call_args.kwargs["verification_url"]
            token = parse_qs(urlsplit(verification_url).query)["token"][0]
            verified = self.client.get("/auth/verify-email", params={"token": token})
            self.assertEqual(verified.status_code, 200, verified.text)
            self.assertTrue(verified.json()["user"]["email_verified"])

        persisted = get_user_auth_by_email(email)
        self.assertEqual(persisted["id"], user["id"])
        self.assertNotEqual(persisted["password_hash"], password)
        self.assertEqual(self.client.post("/auth/login", json={"email": email, "password": "incorrect"}).status_code, 401)
        login = self.client.post("/auth/login", json=credentials)
        self.assertEqual(login.status_code, 200, login.text)
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        profile = self.client.get("/auth/me", headers=headers)
        self.assertEqual(profile.status_code, 200, profile.text)
        self.assertEqual(profile.json()["user"]["id"], user["id"])
        self.assertEqual(self.client.post("/auth/logout", headers=headers).status_code, 200)
        self.assertEqual(self.client.get("/auth/me", headers=headers).status_code, 401)

    def test_legacy_routes_blocked_in_full_app(self):
        self.assertEqual(self.client.patch("/billing/plan", json={"plan": "pro"}).status_code, 410)
        self.assertEqual(self.client.get("/history").status_code, 410)
        self.assertEqual(self.client.post("/v2/admin/import/enem/2024").status_code, 410)

    def test_deferred_modules_are_not_exposed(self):
        paths = self.client.get("/openapi.json").json()["paths"]
        inactive = [
            "/billing/checkout", "/billing/webhook",
            "/billing/mercadopago/subscriptions", "/billing/mercadopago/webhook",
            "/billing/cancel", "/chat", "/chat/message", "/chat/entitlement",
            "/question-explanations/generate", "/gamification/summary",
            "/generated-content",
        ]
        for path in inactive:
            with self.subTest(path=path):
                self.assertNotIn(path, paths)
        for path in ("/billing/checkout", "/chat", "/chat/message", "/question-explanations/generate"):
            self.assertEqual(self.client.post(path, json={}).status_code, 404)
        self.assertEqual(self.client.get("/analytics/overview").status_code, 401)
        self.assertEqual(self.client.post("/activity/events", json={"event_type": "question_answered", "module": "study"}).status_code, 401)
        self.assertEqual(self.client.get("/exams").status_code, 200)

    def test_guest_access_has_no_commercial_quota(self):
        for _ in range(5):
            response = self.client.get("/simulados/entitlement")
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertFalse(data["authenticated"])
            self.assertIsNone(data["usage"]["daily_credit_limit"])
            self.assertTrue(data["usage"]["can_generate"])
            self.assertTrue(data["entitlements"]["can_generate_advanced_simulations"])
            self.assertFalse(data["entitlements"]["can_access_advanced_analytics"])
        self.assertEqual(self.client.get("/v2/exams/analytics/overview").status_code, 401)
        self.assertEqual(self.client.get("/v2/simulados/1/analytics").status_code, 401)

    def test_free_account_has_same_educational_access(self):
        user = {"id": 42, "name": "Student", "email": "student@example.com", "plan": "free"}
        with patch("app.api._get_current_user", return_value=user):
            response = self.client.get("/simulados/entitlement")
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertFalse(data["entitlements"]["is_pro"])
        self.assertTrue(data["entitlements"]["can_access_advanced_analytics"])
        self.assertTrue(data["entitlements"]["can_generate_advanced_simulations"])
        self.assertIsNone(data["usage"]["daily_credit_limit"])

    def test_library_submission_does_not_charge_credits(self):
        payload = {"exam_type": "enem", "question_refs": ["sample"] * 20, "answers": ["A"] * 20}
        with patch("app.simulation_library_router.submit_library_simulation", return_value={"total_questions": 20}):
            for _ in range(3):
                response = self.client.post("/simulados/library/submit", json=payload)
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()["access"]["credits_charged"], 0)

    def test_exam_submission_has_no_credit_gate(self):
        user = {"id": 42, "name": "Student", "email": "student@example.com", "plan": "free"}
        result = {"total_questions": 180, "score_percentage": 80.0}
        with patch("app.exams.routers._current_user_optional", return_value=user), patch("app.exams.routers.submit_exam_sheet", return_value=result), patch("app.exams.routers.record_hook_activity_event_repo"):
            response = self.client.post("/v2/exams/1/submit", json={"answers": ["A"] * 180})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["total_questions"], 180)
