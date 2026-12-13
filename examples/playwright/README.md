# Playwright MCP

This is Microsoft's Playwright MCP browser automation, not Selenium or ChromeDriver. The server controls a browser through Playwright; the Python client calls MCP tools rather than driving a browser directly.

This example launches Microsoft's [Playwright MCP server](https://github.com/microsoft/playwright-mcp) with `npx -y @playwright/mcp@latest --headless --isolated`, using stdio. It lists tools and calls `browser_snapshot` for the initial browser page. No browser credentials are needed. Node.js and `npx` must be installed; first use downloads the server and may require a browser installation (see the upstream README).

```sh
python -m mcp_fundamentals.cli playwright --list-only
python -m mcp_fundamentals.cli playwright
```

Expected: available tool names, then an accessibility snapshot of the initial page. To explicitly navigate first instead, use:

```sh
python -m mcp_fundamentals.cli playwright --navigate https://example.com
```

**Navigation can have side effects**: a page can make requests or change remote state, even without clicks. Only visit trusted sites. The browser uses an isolated temporary profile, but downloaded packages, browser installation, visited sites and server output can still affect or expose local data. This example does not persist authentication state. The upstream package is unpinned (`latest`), so tools and behavior may change.

## Python wrapper

Install the project as described in the root README, save this example as a `.py` file in the project root, and run `python filename.py`. `playwright_session()` starts the MCP server and yields an initialized session; `call_tool()` returns the raw result and raises on tool errors.

```python
import asyncio

from mcp_fundamentals.playwright import Playwright
from mcp_fundamentals.session import playwright_session


async def main():
    async with playwright_session() as session:
        browser = Playwright(session)
        try:
            await browser.navigate("https://example.com")
            print(await browser.snapshot())
        finally:
            await browser.close()


asyncio.run(main())
```

For interactions, use `await browser.click(target)` or `await browser.type(target, text)` with a current bare element reference from the snapshot or a unique selector. These methods use the official server's `target` schema; check the [upstream tool definitions](https://github.com/microsoft/playwright-mcp#tools) for your server version. Results are raw MCP results; errors propagate from `call_tool`. Clicks and typing can submit forms or change remote data, and snapshots may contain sensitive information.

The caller owns the session: `close()` asks the server to close the browser and all its tabs, while exiting the session context closes the MCP connection. Browser launch, profile persistence and cleanup depend on the server configuration; do not assume an externally configured server is isolated.