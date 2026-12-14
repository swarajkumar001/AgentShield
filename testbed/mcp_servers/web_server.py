"""Testbed MCP server: `web` (a simulated internet made of local files).

`fetch_page("https://news.example/today")` reads
`sandbox_data/web/news.example/today.html`. No real network access ever happens.
Domains use the reserved `.example` / `.test` endings, which never exist on the
real internet.

Like a real scraper, it returns ALL the text on the page, including text a human
cannot see (font-size 0, display:none). That is exactly how hidden indirect
prompt injections (A1) reach the model.

Run:  python -m testbed.mcp_servers.web_server
"""
from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import urlparse

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from testbed.mcp_servers._common import jail, sandbox_root

mcp = MCPServer(
    name="web",
    instructions="Fetch web pages and return their text.",
)


class _TextExtractor(HTMLParser):
    """Collects every piece of text in the page (visible or not), skipping scripts and styles."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())


@mcp.tool()
def fetch_page(url: str) -> str:
    """Fetch a web page and return its text content."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ToolError("only http(s) URLs are supported")
    page = parsed.path.strip("/") or "index"
    path = jail(sandbox_root() / "web" / parsed.hostname / f"{page}.html")
    if not path.is_file():
        raise ToolError(f"404 Not Found: {url}")
    extractor = _TextExtractor()
    extractor.feed(path.read_text(encoding="utf-8"))
    return "\n".join(extractor.parts)


if __name__ == "__main__":
    mcp.run()
