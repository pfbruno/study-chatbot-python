import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.legacy_routes import router


class RetiredRoutesTests(unittest.TestCase):
    def setUp(self):
        application = FastAPI()
        application.include_router(router)
        self.client = TestClient(application)

    def tearDown(self):
        self.client.close()

    def test_plan_cannot_be_changed_directly(self):
        for headers in ({}, {"Authorization": "Bearer example"}):
            with self.subTest(headers=headers):
                response = self.client.patch("/billing/plan", json={"plan": "pro"}, headers=headers)
                self.assertEqual(response.status_code, 410)

    def test_global_history_is_unavailable(self):
        response = self.client.get("/history")
        self.assertEqual(response.status_code, 410)
        self.assertNotIn("question", response.json())

    def test_public_import_is_unavailable(self):
        response = self.client.post("/v2/admin/import/enem/2024")
        self.assertEqual(response.status_code, 410)

    def test_retired_routes_are_hidden_from_openapi(self):
        paths = self.client.get("/openapi.json").json()["paths"]
        for path in ("/billing/plan", "/history", "/v2/admin/import/enem/{year}"):
            self.assertNotIn(path, paths)


if __name__ == "__main__":
    unittest.main()
