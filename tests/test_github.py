import importlib
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch


class GitHubTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Isolate argument mapping from the separately supplied session helper.
        self.call_tool = AsyncMock()
        session_module = types.ModuleType("mcp_fundamentals.session")
        session_module.call_tool = self.call_tool
        self.modules = patch.dict(sys.modules, {"mcp_fundamentals.session": session_module})
        self.modules.start()
        sys.modules.pop("mcp_fundamentals.github", None)
        self.github_module = importlib.import_module("mcp_fundamentals.github")
        self.session = object()
        self.github = self.github_module.GitHub(self.session)

    def tearDown(self):
        sys.modules.pop("mcp_fundamentals.github", None)
        self.modules.stop()

    async def test_read_operations(self):
        result = object()
        self.call_tool.return_value = result
        cases = [
            (self.github.get_file_contents("o", "r"), "get_file_contents", {"owner": "o", "repo": "r"}),
            (self.github.get_file_contents("o", "r", "src", "refs/heads/main"), "get_file_contents", {"owner": "o", "repo": "r", "path": "src", "ref": "refs/heads/main"}),
            (self.github.list_issues("o", "r", state="OPEN", labels=[], after="cursor", per_page=10), "list_issues", {"owner": "o", "repo": "r", "state": "OPEN", "labels": [], "after": "cursor", "perPage": 10}),
            (self.github.get_issue("o", "r", 42), "issue_read", {"owner": "o", "repo": "r", "issue_number": 42, "method": "get"}),
        ]
        for operation, name, arguments in cases:
            with self.subTest(name=name):
                self.assertIs(await operation, result)
                self.call_tool.assert_awaited_with(self.session, name, arguments)

    async def test_issue_mutations(self):
        result = object()
        self.call_tool.return_value = result
        self.assertIs(await self.github.create_issue("o", "r", "title", body="body", labels=["bug"]), result)
        self.call_tool.assert_awaited_with(self.session, "issue_write", {"owner": "o", "repo": "r", "method": "create", "title": "title", "body": "body", "labels": ["bug"]})
        self.assertIs(await self.github.update_issue("o", "r", 42, state="closed", labels=[], assignees=[]), result)
        self.call_tool.assert_awaited_with(self.session, "issue_write", {"owner": "o", "repo": "r", "method": "update", "issue_number": 42, "state": "closed", "labels": [], "assignees": []})

    async def test_errors_propagate(self):
        self.call_tool.side_effect = ValueError("tool failed")
        with self.assertRaisesRegex(ValueError, "tool failed"):
            await self.github.get_issue("o", "r", 42)