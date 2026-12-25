import json
import unittest
from unittest.mock import patch

import provider_adapters as adapters


class FakeResponse:
    def __init__(self, data):
        self.data = json.dumps(data).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.data


class ProviderAdapterTests(unittest.TestCase):
    def call(self, style, response, api_key="test-key"):
        captured = {}

        def fake_urlopen(request, timeout):
            captured["url"] = request.full_url
            captured["headers"] = dict(request.header_items())
            captured["payload"] = json.loads(request.data.decode())
            return FakeResponse(response)

        with patch.object(adapters.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = adapters.complete(
                style, "", api_key, "test-model", "system", "user",
                256, 0.2, 10
            )
        return result, captured

    def test_openai_responses_normalizes_text_and_usage(self):
        result, req = self.call("openai_responses", {
            "id": "resp_1", "output_text": "hello",
            "usage": {"input_tokens": 10, "output_tokens": 5}
        })
        self.assertEqual(req["url"], "https://api.openai.com/v1/responses")
        self.assertEqual(req["payload"]["instructions"], "system")
        self.assertEqual({k.lower(): v for k, v in req["headers"].items()}["authorization"], "Bearer test-key")
        self.assertEqual(result["choices"][0]["message"]["content"], "hello")
        self.assertEqual(result["usage"]["total_tokens"], 15)

    def test_gemini_normalizes_candidate_and_usage(self):
        result, req = self.call("gemini_generate_content", {
            "candidates": [{"content": {"parts": [{"text": "gemini result"}]}}],
            "usageMetadata": {"promptTokenCount": 7, "candidatesTokenCount": 3,
                              "totalTokenCount": 10}
        })
        self.assertIn(":generateContent", req["url"])
        self.assertEqual({k.lower(): v for k, v in req["headers"].items()}["x-goog-api-key"], "test-key")
        self.assertEqual(result["choices"][0]["message"]["content"], "gemini result")
        self.assertEqual(result["usage"]["total_tokens"], 10)

    def test_anthropic_normalizes_message_and_usage(self):
        result, req = self.call("anthropic_messages", {
            "id": "msg_1", "content": [{"type": "text", "text": "claude result"}],
            "usage": {"input_tokens": 9, "output_tokens": 4}
        })
        self.assertEqual(req["url"], "https://api.anthropic.com/v1/messages")
        headers = {key.lower(): value for key, value in req["headers"].items()}
        self.assertEqual(headers["anthropic-version"], "2026-10-21")
        self.assertEqual(headers["x-api-key"], "test-key")
        self.assertNotIn("temperature", req["payload"])
        self.assertEqual(result["usage"]["total_tokens"], 13)

    def test_existing_openai_compatible_contract_remains_supported(self):
        result, req = self.call("openai_chat_completions", {
            "choices": [{"message": {"content": "legacy"}}],
            "usage": {"prompt_tokens": 2, "completion_tokens": 3, "total_tokens": 5}
        })
        self.assertEqual(req["url"], "https://api.openai.com/v1/chat/completions")
        self.assertEqual(result["choices"][0]["message"]["content"], "legacy")

    def test_unknown_api_style_fails_closed(self):
        with self.assertRaises(ValueError):
            adapters.resolve_base_url("browser_dom_scrape")

    def test_empty_provider_output_fails_closed(self):
        with patch.object(adapters.urllib.request, "urlopen", return_value=FakeResponse({"output": []})):
            with self.assertRaisesRegex(RuntimeError, "empty output_text"):
                adapters.complete("openai_responses", "", "key", "model",
                                  "system", "user", 64, 0.2, 10)


if __name__ == "__main__":
    unittest.main()
