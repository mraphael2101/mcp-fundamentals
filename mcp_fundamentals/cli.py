"""Discover and call one carefully selected tool on each MCP server."""

import argparse
import asyncio
import sys

import httpx

from mcp_fundamentals.config import required_env
from mcp_fundamentals.session import call_tool, github_session, jira_session, playwright_session


def parser():
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="integration", required=True)
    jira = commands.add_parser("jira", help="Discover Atlassian resources")
    jira.add_argument("--list-only", action="store_true", help="Only discover tools")
    github = commands.add_parser("github", help="Read a GitHub repository's root")
    github.add_argument("--list-only", action="store_true", help="Only discover tools")
    github.add_argument("--owner", help="Repository owner")
    github.add_argument("--repo", help="Repository name")
    browser = commands.add_parser("playwright", help="Inspect an isolated browser")
    browser.add_argument("--list-only", action="store_true", help="Only discover tools")
    browser.add_argument("--navigate", metavar="URL", help="Explicitly navigate to a trusted URL (may have side effects)")
    return root


async def discover_and_call(session, tool_name, arguments, list_only=False, *, initialized=False):
    # Initialize the protocol session, then ask the server what it supports.
    if not initialized:
        await session.initialize()
    tools = []
    cursor = None
    while True:
        response = await session.list_tools(cursor=cursor)
        tools.extend(response.tools)
        cursor = response.nextCursor
        if not cursor:
            break
    print("Available tools:", ", ".join(tool.name for tool in tools))
    if list_only:
        return
    if tool_name not in {tool.name for tool in tools}:
        raise ValueError(f"Server did not advertise {tool_name!r}; check its configuration and tool list.")
    # The server validates the arguments against the advertised input schema.
    result = await call_tool(session, tool_name, arguments)
    print(f"\n{tool_name} result:")
    for block in result.content:
        print(getattr(block, "text", str(block)))
    if result.structuredContent is not None:
        print("Structured result:", result.structuredContent)


async def run(args):
    if args.integration == "playwright":
        connection = playwright_session()
        tool = "browser_navigate" if args.navigate else "browser_snapshot"
        arguments = {"url": args.navigate} if args.navigate else {}
    elif args.integration == "jira":
        connection = jira_session()
        tool, arguments = "getAccessibleAtlassianResources", {}
    else:
        if not args.list_only and (not args.owner or not args.repo):
            raise ValueError("GitHub requires --owner and --repo unless --list-only is used.")
        connection = github_session()
        tool, arguments = "get_file_contents", {"owner": args.owner, "repo": args.repo}

    async with connection as session:
        await discover_and_call(session, tool, arguments, args.list_only, initialized=True)


def main():
    args = parser().parse_args()
    try:
        asyncio.run(run(args))
    except (ValueError, OSError, httpx.HTTPError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()