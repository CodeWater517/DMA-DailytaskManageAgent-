import os
from unittest.mock import patch

from django.test import SimpleTestCase

from apps.planner.services import OpenAIPlannerClient


class ProviderConfigTests(SimpleTestCase):
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key", "OPENAI_BASE_URL": "https://example.test/v1"})
    def test_openai_client_uses_base_url_from_settings_or_override(self):
        client = OpenAIPlannerClient(api_key="test-key", base_url="https://example.test/v1")

        self.assertEqual(client.api_key, "test-key")
        self.assertEqual(client.base_url, "https://example.test/v1")
