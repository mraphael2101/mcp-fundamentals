# Jira: Atlassian Rovo MCP

This example uses Atlassian's hosted [Rovo MCP server](https://developer.atlassian.com/cloud/rovo-mcp/) over Streamable HTTP. It lists tools, then calls `getAccessibleAtlassianResources` to identify sites available to your account. It does not create or edit an issue. The result can include sensitive site IDs and URLs.

## Prerequisites and setup

You need an Atlassian Cloud account with Jira access. An administrator must enable API-token authentication for Rovo MCP. Create a **scoped** API token as described in [Atlassian's authentication guide](https://developer.atlassian.com/cloud/rovo-mcp/guides/configuring-authentication-via-api-token); grant only necessary read/search Jira scopes. OAuth is recommended by Atlassian but is not implemented in this example. In an activated project environment, export credentials without putting them in source control:

```sh
export ATLASSIAN_EMAIL='you@example.com'
export ATLASSIAN_API_TOKEN='your-scoped-token'
python -m mcp_fundamentals.cli jira --list-only
python -m mcp_fundamentals.cli jira
```

Expected: tool names, followed by accessible Atlassian resources. Find your site's `cloudId` in the result. You do not need to configure your Jira site URL: the client connects to Atlassian's shared server and passes the `cloudId` to Jira operations. An empty list means no accessible sites. API-token policies, account permissions, available tools and scopes vary by tenant. See [supported tools](https://developer.atlassian.com/cloud/rovo-mcp/guides/supported-tools). Do not paste credentials or private results into issues.

```text
List accessible sites --> choose a cloudId --> search or read issues
                                              |
                                              v
                              list transitions --> choose ID --> transition issue
```

Transitioning an issue changes real data; it is optional and requires permission.

## Reusable Jira client

With the same credentials exported, save this as a `.py` file in the project root and run `python filename.py`. Replace the site ID, project and issue key with values you can access:

```python
import asyncio

from mcp_fundamentals.jira import Jira
from mcp_fundamentals.session import jira_session


async def main():
    async with jira_session() as session:
        jira = Jira(session)
        print(await jira.list_resources())
        cloud_id = "your-cloud-id"
        print(await jira.get_issue(cloud_id, "PROJ-123"))
        print(await jira.search_jql(cloud_id, "project = PROJ ORDER BY updated DESC"))
        print(await jira.search_status(cloud_id, "In Progress"))
        print(await jira.list_transitions(cloud_id, "PROJ-123"))


asyncio.run(main())
```

Each method returns the complete MCP result; tool errors raise rather than being suppressed. Results may contain private data. `list_transitions` uses the v2 `executeRead` runner for the deferred `listJiraIssueTransitions` operation. Other wrapper methods call their named tools directly; Atlassian may move tools to deferred discovery, so some calls may fail if the server no longer exposes them directly. Consult the [Rovo catalog](https://developer.atlassian.com/cloud/rovo-mcp/guides/supported-tools/) and your session's advertised tools.

### Mutations: create and transition

These calls **change real Jira data**. Run them only with explicit authorization, suitable write scopes and project permissions, preferably in a test project. A project may require additional fields or workflow conditions. Inside the session block above, after reviewing the issue and available transitions, you can explicitly opt in:

```python
created = await jira.create_issue(cloud_id, "PROJ", "Task", "Example task", "Example description")
print(created)
# Choose the transition ID from list_transitions for this exact issue.
result = await jira.transition_issue(cloud_id, "PROJ-123", "31")
print(result)
```

Never assume `31` is valid for your issue. The current v2 transition tool uses `transitionId` (see [Atlassian's server issue](https://github.com/atlassian/atlassian-mcp-server/issues/306)); older examples using a `transition` object may not work.