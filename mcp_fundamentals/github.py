"""Fundamental GitHub operations on an initialized MCP session."""

from mcp_fundamentals.session import call_tool


def _arguments(required, **optional):
    return {**required, **{key: value for key, value in optional.items() if value is not None}}


class GitHub:
    def __init__(self, session):
        self.session = session

    async def get_file_contents(self, owner, repo, path=None, ref=None):
        arguments = _arguments({"owner": owner, "repo": repo}, path=path, ref=ref)
        return await call_tool(self.session, "get_file_contents", arguments)

    async def list_issues(self, owner, repo, *, state=None, labels=None, after=None, per_page=None):
        arguments = _arguments({"owner": owner, "repo": repo}, state=state, labels=labels, after=after, perPage=per_page)
        return await call_tool(self.session, "list_issues", arguments)

    async def get_issue(self, owner, repo, issue_number):
        arguments = {"method": "get", "owner": owner, "repo": repo, "issue_number": issue_number}
        return await call_tool(self.session, "issue_read", arguments)

    async def create_issue(self, owner, repo, title, *, body=None, labels=None, assignees=None):
        arguments = _arguments({"method": "create", "owner": owner, "repo": repo, "title": title}, body=body, labels=labels, assignees=assignees)
        return await call_tool(self.session, "issue_write", arguments)

    async def update_issue(self, owner, repo, issue_number, *, title=None, body=None, state=None, labels=None, assignees=None):
        arguments = _arguments({"method": "update", "owner": owner, "repo": repo, "issue_number": issue_number}, title=title, body=body, state=state, labels=labels, assignees=assignees)
        return await call_tool(self.session, "issue_write", arguments)