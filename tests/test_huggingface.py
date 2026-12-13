import json
import os
import unittest
from unittest.mock import patch

import httpx

from mcp_fundamentals.huggingface import ENDPOINT, chat


class HuggingFaceTests(unittest.TestCase):
    def test_chat_sends_messages_and_returns_tool_calls(self):
        def handler(request):
            self.assertEqual(str(request.url), ENDPOINT)
            self.assertEqual(request.headers["authorization"], "Bearer secret")
            body = json.loads(request.content)
            self.assertEqual(body["model"], "example/model")
            self.assertEqual(body["messages"], [{"role": "user", "content": "Hi"}])
            self.assertEqual(body["tools"], [{"type": "function"}])
            return httpx.Response(200, json={"choices": [{"message": {"tool_calls": [{"id": "1"}]}}]})

        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            result = chat([{"role": "user", "content": "Hi"}], token="secret", model="example/model", tools=[{"type": "function"}], client=client)
        self.assertEqual(result["tool_calls"][0]["id"], "1")

    def test_missing_configuration(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "HF_TOKEN"):
                chat([])
            with self.assertRaisesRegex(ValueError, "HF_MODEL"):
                chat([], token="token")

    def test_http_and_malformed_response_errors(self):
        for response, error in [(httpx.Response(401), httpx.HTTPStatusError), (httpx.Response(200, json={"choices": []}), ValueError)]:
            with self.subTest(error=error), httpx.Client(transport=httpx.MockTransport(lambda request: response)) as client:
                with self.assertRaises(error):
                    chat([], token="token", model="model", client=client)


if __name__ == "__main__":
    unittest.main()