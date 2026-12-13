import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch


class PlaywrightTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Isolate the wrapper from the session transport and its dependencies.
        self.call_tool = AsyncMock()
        session_module = types.ModuleType("mcp_fundamentals.session")
        session_module.call_tool = self.call_tool
        path = Path(__file__).resolve().parents[1] / "mcp_fundamentals" / "playwright.py"
        spec = importlib.util.spec_from_file_location("playwright_under_test", path)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"mcp_fundamentals.session": session_module}):
            spec.loader.exec_module(module)
        self.session = object()
        self.browser = module.Playwright(self.session)

    async def test_operations_forward_arguments_and_return_raw_result(self):
        result = object()
        self.call_tool.return_value = result
        operations = [
            (self.browser.navigate("https://example.com"), "browser_navigate", {"url": "https://example.com"}),
            (self.browser.snapshot(), "browser_snapshot", {}),
            (self.browser.click("e1"), "browser_click", {"target": "e1"}),
            (self.browser.type("e2", "hello"), "browser_type", {"target": "e2", "text": "hello"}),
            (self.browser.close(), "browser_close", {}),
        ]
        for operation, name, arguments in operations:
            with self.subTest(name=name):
                self.assertIs(await operation, result)
                self.call_tool.assert_awaited_with(self.session, name, arguments)
        self.assertEqual(self.call_tool.await_count, len(operations))

    async def test_errors_propagate(self):
        self.call_tool.side_effect = ValueError("tool failed")
        with self.assertRaisesRegex(ValueError, "tool failed"):
            await self.browser.snapshot()


if __name__ == "__main__":
    unittest.main()