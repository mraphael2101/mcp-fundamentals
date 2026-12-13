# GitHub MCP

This example connects to the official [GitHub MCP server](https://github.com/github/github-mcp-server) at its [read-only hosted endpoint](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md). It discovers tools, then calls `get_file_contents` to list the root of a repository you can access. It does not modify the repository.

## Prerequisites and run

You need a GitHub account and an appropriately scoped personal access token. Prefer a fine-grained token restricted to the target repository and necessary read permissions (including repository contents read). Organization policies may restrict access. With the project environment activated:

```sh
export GITHUB_PERSONAL_ACCESS_TOKEN='your-token'
python -m mcp_fundamentals.cli github --list-only
python -m mcp_fundamentals.cli github --owner github --repo github-mcp-server
```

Expected: available tool names, then the repository's root listing. Replace the owner and repository with your own accessible target. Private results can contain sensitive data. Tool availability and rate limits depend on your account and the server.

## Python wrapper

`GitHub` accepts an already initialized MCP `ClientSession` and returns raw MCP results. It delegates errors to `call_tool`. It supports `get_file_contents`, `list_issues`, `get_issue`, `create_issue`, and `update_issue`; optional arguments are omitted when `None`. Issue lists use cursor pagination (`after` and `per_page`). See the [official tool schemas](https://github.com/github/github-mcp-server#tools) for supported values and server availability.

Install the project dependencies and set `GITHUB_PERSONAL_ACCESS_TOKEN` as above. Save the example below as a `.py` file in the project root and run it with `python filename.py`.

Read-only use (the default):

```python
import asyncio
from mcp_fundamentals.github import GitHub
from mcp_fundamentals.session import github_session

async def main():
    async with github_session() as session:
        github = GitHub(session)
        print(await github.get_file_contents("github", "github-mcp-server", path="/"))
        print(await github.list_issues("github", "github-mcp-server", per_page=5))

asyncio.run(main())
```

`create_issue` and `update_issue` change real GitHub issues. Only run this separate example on a repository you are authorized to modify, replacing the owner, repository and issue number:

```python
import asyncio
from mcp_fundamentals.github import GitHub
from mcp_fundamentals.session import github_session

async def main():
    async with github_session(write=True) as session:
        github = GitHub(session)
        print(await github.create_issue("OWNER", "REPO", "Example issue", body="Details"))
        print(await github.update_issue("OWNER", "REPO", 123, state="closed"))

asyncio.run(main())
```

Prefer a fine-grained token restricted to the target repository: Contents read for files, Issues read for issue reads, and Issues read and write for mutations. A classic token generally needs `repo` for private repositories; organization policy and repository access still apply. The write-enabled endpoint and server configuration must expose `issue_write`; write access is never enabled by the wrapper itself. GitHub has reported that empty `title` or `body` updates may be ignored, so do not rely on an empty string to clear them. Treat timeouts on writes as ambiguous and check the issue before retrying.