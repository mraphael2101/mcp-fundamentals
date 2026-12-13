"""Connections and shared operations for the example MCP clients."""

import base64
from contextlib import asynccontextmanager

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

from mcp_fundamentals.config import required_env


async def call_tool(session, name, arguments):
    """Call a server tool and return its complete MCP result, or raise on error."""
    result = await session.call_tool(name, arguments=arguments)
    if result.isError:
        raise ValueError(f"Tool {name!r} failed: {result.content}")
    return result


@asynccontextmanager
async def _http_session(url, authorization):
    async with httpx.AsyncClient(headers={"Authorization": authorization}, follow_redirects=True, timeout=30) as client:
        async with streamable_http_client(url, http_client=client) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                yield session


@asynccontextmanager
async def jira_session():
    credentials = f"{required_env('ATLASSIAN_EMAIL')}:{required_env('ATLASSIAN_API_TOKEN')}"
    token = base64.b64encode(credentials.encode()).decode()
    async with _http_session("https://mcp.atlassian.com/v2/mcp", f"Basic {token}") as session:
        yield session


@asynccontextmanager
async def github_session(*, write=False):
    """Use GitHub's read-only endpoint unless writes are explicitly requested."""
    endpoint = "https://api.githubcopilot.com/mcp/" + ("" if write else "readonly")
    async with _http_session(endpoint, f"Bearer {required_env('GITHUB_PERSONAL_ACCESS_TOKEN')}") as session:
        yield session


@asynccontextmanager
async def playwright_session():
    params = StdioServerParameters(command="npx", args=["-y", "@playwright/mcp@latest", "--headless", "--isolated"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session