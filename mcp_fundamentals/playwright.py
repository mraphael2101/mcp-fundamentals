"""Basic browser operations through Microsoft's Playwright MCP server."""

from mcp_fundamentals.session import call_tool


class Playwright:
    """Use an already initialized MCP session; the caller owns its lifecycle."""

    def __init__(self, session):
        self.session = session

    async def navigate(self, url):
        return await call_tool(self.session, "browser_navigate", {"url": url})

    async def snapshot(self):
        return await call_tool(self.session, "browser_snapshot", {})

    async def click(self, target):
        return await call_tool(self.session, "browser_click", {"target": target})

    async def type(self, target, text):
        return await call_tool(self.session, "browser_type", {"target": target, "text": text})

    async def close(self):
        return await call_tool(self.session, "browser_close", {})