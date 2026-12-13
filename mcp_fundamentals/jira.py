"""Small wrappers around Atlassian Rovo MCP's Jira operations."""

import json

from mcp_fundamentals.session import call_tool


class Jira:
    """Use an already initialized MCP session; results are returned unchanged."""

    def __init__(self, session):
        self.session = session

    async def list_resources(self):
        return await call_tool(self.session, "getAccessibleAtlassianResources", {})

    async def get_issue(self, cloud_id, issue_id_or_key):
        return await call_tool(self.session, "getJiraIssue", {
            "cloudId": cloud_id, "issueIdOrKey": issue_id_or_key,
        })

    async def search_jql(self, cloud_id, jql):
        return await call_tool(self.session, "searchJiraIssuesUsingJql", {
            "cloudId": cloud_id, "jql": jql,
        })

    async def search_status(self, cloud_id, status):
        return await self.search_jql(cloud_id, f"status = {json.dumps(status, ensure_ascii=False)}")

    async def create_issue(self, cloud_id, project_key, issue_type_name, summary, description=None):
        """Create a real Jira issue; requires write permission."""
        arguments = {
            "cloudId": cloud_id, "projectKey": project_key,
            "issueTypeName": issue_type_name, "summary": summary,
        }
        if description is not None:
            arguments["description"] = description
        return await call_tool(self.session, "createJiraIssue", arguments)

    async def list_transitions(self, cloud_id, issue_id_or_key):
        return await call_tool(self.session, "executeRead", {
            "name": "listJiraIssueTransitions", "cloudId": cloud_id,
            "inputs": {"issueIdOrKey": issue_id_or_key},
        })

    async def transition_issue(self, cloud_id, issue_id_or_key, transition_id):
        """Apply a real workflow transition; requires write permission."""
        return await call_tool(self.session, "transitionJiraIssue", {
            "cloudId": cloud_id, "issueIdOrKey": issue_id_or_key,
            "transitionId": transition_id,
        })