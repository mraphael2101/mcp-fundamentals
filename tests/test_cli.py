import argparse
import os
import sys
import unittest
from contextlib import asynccontextmanager, redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from mcp_fundamentals.cli import discover_and_call, parser, required_env, run


def page(names, cursor=None):
    return SimpleNamespace(tools=[SimpleNamespace(name=name) for name in names], nextCursor=cursor)


class ClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio_session(self):
        server = Path(__file__).with_name("fixture_server.py")
        params = StdioServerParameters(command=sys.executable, args=[str(server)])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                with redirect_stdout(StringIO()) as output:
                    await discover_and_call(session, "greet", {"name": "MCP"})
        self.assertIn("Hello, MCP!", output.getvalue())

    async def test_pagination_and_call(self):
        session = SimpleNamespace(
            initialize=AsyncMock(),
            list_tools=AsyncMock(side_effect=[page(["other"], "next"), page(["read"])]),
            call_tool=AsyncMock(return_value=SimpleNamespace(isError=False, content=[SimpleNamespace(text="result")], structuredContent=None)),
        )
        with redirect_stdout(StringIO()) as output:
            await discover_and_call(session, "read", {"id": 1})
        self.assertIn("other, read", output.getvalue())
        self.assertIn("result", output.getvalue())
        session.list_tools.assert_any_await(cursor="next")
        session.call_tool.assert_awaited_once_with("read", arguments={"id": 1})

    async def test_list_only_does_not_call(self):
        session = SimpleNamespace(initialize=AsyncMock(), list_tools=AsyncMock(return_value=page([])), call_tool=AsyncMock())
        with redirect_stdout(StringIO()):
            await discover_and_call(session, "missing", {}, True)
        session.call_tool.assert_not_awaited()

    async def test_missing_tool_and_tool_error(self):
        session = SimpleNamespace(initialize=AsyncMock(), list_tools=AsyncMock(return_value=page(["read"])), call_tool=AsyncMock())
        with redirect_stdout(StringIO()), self.assertRaisesRegex(ValueError, "did not advertise"):
            await discover_and_call(session, "missing", {})
        session.call_tool.return_value = SimpleNamespace(isError=True, content=["denied"])
        with redirect_stdout(StringIO()), self.assertRaisesRegex(ValueError, "denied"):
            await discover_and_call(session, "read", {})

    async def test_github_requires_repository_before_connecting(self):
        args = argparse.Namespace(integration="github", list_only=False, owner=None, repo=None)
        with self.assertRaisesRegex(ValueError, "--owner and --repo"):
            await run(args)

    async def test_dispatch_uses_initialized_shared_sessions(self):
        session = object()

        @asynccontextmanager
        async def connection():
            yield session

        cases = [
            ("jira", ["jira"], "getAccessibleAtlassianResources", {}),
            ("github", ["github", "--owner", "o", "--repo", "r"], "get_file_contents", {"owner": "o", "repo": "r"}),
            ("playwright", ["playwright", "--navigate", "https://example.com"], "browser_navigate", {"url": "https://example.com"}),
        ]
        for integration, argv, tool, arguments in cases:
            with self.subTest(integration=integration), patch(f"mcp_fundamentals.cli.{integration}_session", connection), patch("mcp_fundamentals.cli.discover_and_call", new_callable=AsyncMock) as discover:
                await run(parser().parse_args(argv))
                discover.assert_awaited_once_with(session, tool, arguments, False, initialized=True)


class ConfigurationTests(unittest.TestCase):
    def test_required_environment(self):
        with patch.dict(os.environ, {"EXAMPLE_TOKEN": "  "}):
            with self.assertRaisesRegex(ValueError, "EXAMPLE_TOKEN"):
                required_env("EXAMPLE_TOKEN")
        with patch.dict(os.environ, {"EXAMPLE_TOKEN": " token "}):
            self.assertEqual(required_env("EXAMPLE_TOKEN"), "token")

    def test_browser_navigation_is_opt_in(self):
        args = parser().parse_args(["playwright"])
        self.assertIsNone(args.navigate)
        args = parser().parse_args(["playwright", "--navigate", "https://example.com"])
        self.assertEqual(args.navigate, "https://example.com")


if __name__ == "__main__":
    unittest.main()