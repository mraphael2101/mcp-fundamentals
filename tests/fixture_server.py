from mcp.server.fastmcp import FastMCP

server = FastMCP("test server")


@server.tool()
def greet(name: str) -> str:
    return f"Hello, {name}!"


if __name__ == "__main__":
    server.run(transport="stdio")