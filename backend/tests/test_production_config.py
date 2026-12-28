from django.test import SimpleTestCase, override_settings

from config.database import postgres_config


class ProductionConfigTests(SimpleTestCase):
    def test_database_tls_is_mandatory(self):
        self.assertEqual(
            postgres_config("postgresql://user:pass@example.org/db")["OPTIONS"][
                "sslmode"
            ],
            "verify-full",
        )
        for mode in ["disable", "prefer", "require", "verify-ca"]:
            with self.assertRaises(RuntimeError):
                postgres_config(f"postgresql://user:pass@example.org/db?sslmode={mode}")

    @override_settings(DEBUG=False, SECURE_SSL_REDIRECT=False)
    def test_production_security_headers(self):
        response = self.client.get("/api/health/")
        for header in [
            "Content-Security-Policy",
            "X-Frame-Options",
            "X-Content-Type-Options",
            "Permissions-Policy",
        ]:
            self.assertIn(header, response)
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertNotIn("unsafe-eval", response["Content-Security-Policy"])
