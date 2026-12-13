# MCP fundamentals in Python

Learn MCP by connecting a small Python client to real Jira, GitHub and Playwright MCP servers. No LLM is required for those examples; an optional hosted Hugging Face chat wrapper is also included.

## How it fits together

```text
Your Python code or CLI
        |
        v
MCP client and session
        |
        +-- HTTP --> GitHub MCP server --> GitHub
        +-- HTTP --> Atlassian MCP server --> Jira
        +-- stdio -> Playwright MCP server --> browser
```

The client sends tool requests to a server and receives results. HTTP connects to hosted servers; stdio connects to a locally started process. The optional Hugging Face wrapper is separate and does not call these MCP tools.

See [MCP concepts](docs/concepts.md) for hosts, clients, servers and capabilities.

## Quick start

Install Python 3.10 or later, then from the project root:

```sh
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m mcp_fundamentals.cli --help
```

Use any installed Python version >=3.10 in place of `python3.10`. For Windows, activate with `.venv\Scripts\activate`. The existing `.env.example` lists credential names; export the appropriate variables in your shell. It is not automatically loaded. Never commit tokens, browser profiles, or output containing private data.

To discover GitHub MCP tools, export a fine-grained GitHub token with read-only access:

```sh
export GITHUB_PERSONAL_ACCESS_TOKEN='your-token'
python -m mcp_fundamentals.cli github --list-only
```

The command prints the available tools without calling one. See the [GitHub](examples/github/README.md), [Jira](examples/jira/README.md), and [Playwright](examples/playwright/README.md) guides for full examples and prerequisites.

## Reusable Python clients

The integration modules expose async methods that call MCP tools and return their complete results. Save this example as `browser_demo.py` in the project root and run `python browser_demo.py` with Node.js and `npx` installed:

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

Playwright MCP controls its own browser, not Selenium ChromeDriver. Navigation and interactions can have side effects. The [Playwright guide](examples/playwright/README.md) covers clicks and typing; the [Jira guide](examples/jira/README.md) covers searching, creating and transitioning issues; and the [GitHub guide](examples/github/README.md) covers repository contents and issues. Jira and GitHub writes change real data and require suitable permissions; GitHub writes additionally require `github_session(write=True)`. These wrappers call specific server tools; they are not a general-purpose AI assistant.

## Optional Hugging Face model

The REST wrapper calls a hosted model, so no local model is needed. Create a [Hugging Face token](https://huggingface.co/settings/tokens) with Inference Providers permission and select an available chat model from the [model list](https://huggingface.co/docs/inference-providers/hub-api). Copy `.env.example` to `.env`, fill in `HF_TOKEN` and `HF_MODEL`, then export them in your shell (the application does not load `.env` automatically). For example:

```sh
export HF_TOKEN='your-token'
export HF_MODEL='your-model-id'
python -m mcp_fundamentals.huggingface 'Explain MCP tools briefly.'
```

An open-weight model is not necessarily free to run remotely: [Hugging Face pricing](https://huggingface.co/docs/inference-providers/pricing) states free accounts have no included inference credits. Providers may offer temporary free models; check current availability, prices and account eligibility before making requests. Requests may incur charges. Prompts are sent to Hugging Face and its inference provider; do not send secrets or private data without authorization.

`mcp_fundamentals.huggingface.chat` accepts messages and optional OpenAI-format tool definitions, and returns the assistant message, including any proposed tool calls. It does **not** connect to MCP, execute tools, or automatically send MCP results to the model. The existing MCP examples remain independent; building a host with explicit approval is a separate step.

## Learning path

1. Read [MCP concepts](docs/concepts.md).
2. Try [GitHub](examples/github/README.md), then [Jira](examples/jira/README.md).
3. Try [Playwright](examples/playwright/README.md) to compare a local stdio server with hosted HTTP servers.
4. Read `mcp_fundamentals/cli.py` for discovery, then the integration modules and `session.py` for reusable tool calls. Use `--list-only` with any integration to stop after discovery.

## Project layout

- `mcp_fundamentals/cli.py`: discovery and simple command-line examples.
- `mcp_fundamentals/session.py`: initialized MCP connections and shared tool calls.
- `mcp_fundamentals/jira.py`, `github.py`, `playwright.py`: reusable integration operations.
- `mcp_fundamentals/huggingface.py`: optional hosted chat REST wrapper.
- `docs/`: protocol concepts; `examples/`: integration-specific instructions.
- `tests/`: offline unit tests; `pyproject.toml`: dependencies and package metadata.

## Troubleshooting

- Check Python version (`python --version`) and install the project in an activated environment.
- Authentication or permission errors: verify token scope, server access, repository or Atlassian site access, and any organization policy. The Jira example requires an admin to allow API-token authentication; OAuth is not implemented here.
- Missing tools: use `--list-only` and check the server documentation; available tools can vary by account and server version. Jira can also advertise some tools through deferred discovery, which these simple wrappers do not implement generally.
- Playwright requires Node.js, `npx`, network access for the initial package download, and a supported browser installation. See its guide.
- Calls may expose returned private data in your terminal. Treat output as sensitive.

Run offline tests with `python -m unittest discover -s tests -v`. Real integrations require network access, appropriate accounts and credentials; the tests do not exercise those services.