"""Test the deployment credential handoff using synthetic data, never live secrets."""
import io
import json
import unittest
from pathlib import Path
from unittest.mock import Mock

from scripts.barista.deploy_worker import deploy, ready, validate_deployment_config, verify


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        """Use fake values that are safe to inspect in test assertions."""
        self.env = {
            "GEMINI_API_KEY": "synthetic-test-only",
            "CLOUDFLARE_API_TOKEN": "synthetic-token",
            "CLOUDFLARE_ACCOUNT_ID": "test-account",
            "BARISTA_ENDPOINT": "https://barista.example",
            "ENABLE_LIVE": "true",
        }

    def test_both_modes_upload_secret_without_command_line_value(self):
        """Live and disabled deployments supply the same encrypted binding."""
        for mode in ("true", "false"):
            self.env["ENABLE_LIVE"] = mode
            path = None

            def run(args, **kwargs):
                """Inspect the ephemeral synthetic JSON and command while it exists."""
                nonlocal path
                self.assertIn(f"BARISTA_ENABLED:{mode}", args)
                self.assertNotIn(self.env["GEMINI_API_KEY"], args)
                path = Path(args[args.index("--secrets-file") + 1])
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(json.loads(path.read_text()), {"GEMINI_API_KEY": self.env["GEMINI_API_KEY"]})
                self.assertTrue(kwargs["check"])

            deploy(self.env, run)
            self.assertFalse(path.exists())

    def test_missing_key_or_invalid_mode_stops_before_deployment(self):
        """Do not upload a Worker without the required credential."""
        run = Mock()
        for mode in ("true", "false"):
            with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
                deploy({**self.env, "ENABLE_LIVE": mode, "GEMINI_API_KEY": ""}, run)
        with self.assertRaisesRegex(ValueError, "ENABLE_LIVE"):
            validate_deployment_config({**self.env, "ENABLE_LIVE": "invalid"})
        run.assert_not_called()

    def test_readiness_requires_binding_mode_and_new_version(self):
        """An old deployment, missing key or wrong mode cannot report success."""
        health = {"state": "healthy", "deploymentCheck": "credential-binding-v1",
                  "credentialsReady": True, "liveEnabled": True}
        self.assertTrue(ready(health, True))
        self.assertFalse(ready(health, False))
        self.assertFalse(ready({**health, "credentialsReady": False}, True))
        self.assertFalse(ready({"state": "healthy"}, True))
        opener = Mock(return_value=io.BytesIO(json.dumps(health).encode()))
        verify("https://barista.example", True, opener=opener, sleep=Mock())
        opener.assert_called_once_with("https://barista.example/api/health", timeout=10)
        bad = Mock(side_effect=lambda *_args, **_kwargs: io.BytesIO(b'{"state":"healthy"}'))
        with self.assertRaisesRegex(RuntimeError, "did not confirm"):
            verify("https://barista.example", True, opener=bad, sleep=Mock())
        self.assertEqual(bad.call_count, 6)
