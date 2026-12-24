from django.contrib.staticfiles import finders
from django.test import SimpleTestCase


class SwaggerTests(SimpleTestCase):
    def test_swagger_page_is_public_and_uses_local_assets(self):
        response = self.client.get("/api/docs/")
        self.assertContains(response, "SwaggerUIBundle")
        for filename in ["swagger-ui-bundle.js", "swagger-ui.css"]:
            path = "drf_spectacular_sidecar/swagger-ui-dist/" + filename
            self.assertContains(response, "/static/" + path)
            self.assertIsNotNone(finders.find(path))

    def test_schema_includes_business_endpoints_filters_report_and_token_auth(self):
        response = self.client.get("/api/schema/?format=json")
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        for resource in ["clubs", "climbers", "mountains", "ascents", "participants"]:
            self.assertIn("post", schema["paths"][f"/api/{resource}/"])
            self.assertIn("patch", schema["paths"][f"/api/{resource}/{{id}}/"])
        for name in ["mountain-climbers", "mountains-without-ascents", "climber-ascents"]:
            self.assertIn("get", schema["paths"][f"/api/statistics/{name}/"])
        report = schema["paths"]["/api/reports/ascents/"]["get"]
        self.assertEqual({p["name"] for p in report["parameters"] if p.get("required")}, {
            "date_from", "date_to",
        })
        self.assertIn("AscentReport", schema["components"]["schemas"])
        ascent = schema["components"]["schemas"]["Ascent"]["properties"]
        self.assertTrue(ascent["participants"]["readOnly"])
        self.assertTrue(ascent["climbers"]["readOnly"])
        self.assertNotIn("climbers", schema["components"]["schemas"]["AscentRequest"]["properties"])
        auth = schema["components"]["securitySchemes"]["tokenAuth"]
        self.assertEqual((auth["in"], auth["name"]), ("header", "Authorization"))
        self.assertIn("post", schema["paths"]["/auth/token/login/"])
        logout = schema["paths"]["/auth/token/logout/"]["post"]
        self.assertIn("204", logout["responses"])
        self.assertNotIn("requestBody", logout)
