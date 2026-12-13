# MCP concepts

The [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro) standardizes how an application exchanges context and actions with external systems.

- **Host:** the application coordinating the experience (often an AI assistant). Here, our CLI is a minimal host; it has no model.
- **Client:** the host's protocol connection to a server. It initializes a session, discovers capabilities, and makes requests. A host can use multiple clients.
- **Server:** a process or service exposing capabilities, such as GitHub's hosted MCP server or Microsoft's Playwright MCP process.
- **Tools:** callable operations, with names and input schemas. A tool can read data or change the world: inspect and authorize it before calling.
- **Resources:** URI-addressed context provided by a server, such as a document. Clients can list and read resources when supported.
- **Prompts:** reusable, server-provided message templates; they are not the same as a tool call. Clients can list and retrieve them when supported.
- **Transports:** how messages travel. This project uses Streamable HTTP for hosted servers and stdio (stdin/stdout) for a child process. Older servers may use legacy HTTP+SSE. Standard output of a stdio server is reserved for protocol messages.

The CLI initializes a connection, lists tools (including paginated results), and calls a named tool. The Python wrappers instead call specific tools directly. Each server decides which capabilities it offers; these examples demonstrate tools, not resource or prompt handling. Discovery is not authorization: use least-privilege credentials and review side effects independently.

## A tool call

```text
CLI                 MCP server                 GitHub, Jira or browser
 |                       |                              |
 |-- initialize -------->|                              |
 |-- list tools -------->|                              |
 |<-- available tools ---|                              |
 |-- call a tool ------->|-- perform operation -------->|
 |<-- result ------------|<-- operation result ---------|
```

With `--list-only`, the CLI stops after listing tools. The reusable wrappers use an initialized session and call specific tools without first listing them.

Further reading: [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture), [Python SDK](https://github.com/modelcontextprotocol/python-sdk/tree/v1.x).