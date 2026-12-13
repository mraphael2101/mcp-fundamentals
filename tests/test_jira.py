import unittest
from unittest.mock import AsyncMock, patch

from mcp_fundamentals.jira import Jira


class JiraTests(unittest.IsolatedAsyncioTestCase):
    async def test_operations(self):
        session = object()
        result = object()
        jira = Jira(session)
        cases = [
            (jira.list_resources(), "getAccessibleAtlassianResources", {}),
            (jira.get_issue("site", "P-1"), "getJiraIssue", {"cloudId": "site", "issueIdOrKey": "P-1"}),
            (jira.search_jql("site", "project = P"), "searchJiraIssuesUsingJql", {"cloudId": "site", "jql": "project = P"}),
            (jira.search_status("site", 'In "Review"'), "searchJiraIssuesUsingJql", {"cloudId": "site", "jql": 'status = "In \\"Review\\""'}),
            (jira.create_issue("site", "P", "Task", "Title"), "createJiraIssue", {"cloudId": "site", "projectKey": "P", "issueTypeName": "Task", "summary": "Title"}),
            (jira.create_issue("site", "P", "Bug", "Title", "Details"), "createJiraIssue", {"cloudId": "site", "projectKey": "P", "issueTypeName": "Bug", "summary": "Title", "description": "Details"}),
            (jira.list_transitions("site", "P-1"), "executeRead", {"name": "listJiraIssueTransitions", "cloudId": "site", "inputs": {"issueIdOrKey": "P-1"}}),
            (jira.transition_issue("site", "P-1", "31"), "transitionJiraIssue", {"cloudId": "site", "issueIdOrKey": "P-1", "transitionId": "31"}),
        ]
        with patch("mcp_fundamentals.jira.call_tool", new_callable=AsyncMock, return_value=result) as call:
            for operation, name, arguments in cases:
                with self.subTest(name=name, arguments=arguments):
                    self.assertIs(await operation, result)
                    call.assert_awaited_with(session, name, arguments)
            self.assertEqual(call.await_count, len(cases))

    async def test_errors_propagate(self):
        with patch("mcp_fundamentals.jira.call_tool", new_callable=AsyncMock, side_effect=ValueError("denied")):
            with self.assertRaisesRegex(ValueError, "denied"):
                await Jira(object()).transition_issue("site", "P-1", "31")


if __name__ == "__main__":
    unittest.main()