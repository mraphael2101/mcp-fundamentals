import os
import unittest
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from mcp_fundamentals.session import call_tool, github_session, jira_session


class SessionTests(unittest.IsolatedAsyncioTestCase):
    async def test_call_returns_result_and_raises_on_error(self):
        result = SimpleNamespace(isError=False, content=[])
        session = SimpleNamespace(call_tool=AsyncMock(return_value=result))
        self.assertIs(await call_tool(session, "example", {"x": 1}), result)
        session.call_tool.assert_awaited_once_with("example", arguments={"x": 1})
        session.call_tool.return_value = SimpleNamespace(isError=True, content=["denied"])
        with self.assertRaisesRegex(ValueError, "denied"):
            await call_tool(session, "example", {})

    async def test_github_write_is_opt_in(self):
        calls = []

        @asynccontextmanager
        async def fake_session(url, authorization):
            calls.append((url, authorization))
            yield "session"

        with patch.dict(os.environ, {"GITHUB_PERSONAL_ACCESS_TOKEN": "secret"}), patch("mcp_fundamentals.session._http_session", fake_session):
            async with github_session() as session:
                self.assertEqual(session, "session")
            async with github_session(write=True):
                pass
        self.assertEqual(calls, [
            ("https://api.githubcopilot.com/mcp/readonly", "Bearer secret"),
            ("https://api.githubcopilot.com/mcp/", "Bearer secret"),
        ])

    async def test_jira_requires_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "ATLASSIAN_EMAIL"):
                async with jira_session():
                    pass