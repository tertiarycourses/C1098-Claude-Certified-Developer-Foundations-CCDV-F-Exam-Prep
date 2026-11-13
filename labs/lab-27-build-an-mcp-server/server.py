# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=2.0"]
# ///
"""Kestrel inventory MCP server: two tools, one resource, one prompt, over stdio.

Run by an MCP client (Claude Code, or lab.py), never by hand: on stdio, the client
launches this file as a subprocess and talks JSON-RPC over its stdin and stdout.
In mcp 2.x the high-level server class is MCPServer (it was FastMCP in mcp 1.x).
"""
import json
import logging
import sys
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

# stdout carries the protocol. Anything you print() there corrupts it. Log to stderr.
logging.basicConfig(level=logging.INFO, stream=sys.stderr, format="[kestrel-inventory] %(message)s")
log = logging.getLogger("kestrel-inventory")

DATA = json.loads((Path(__file__).resolve().parent / "inventory.json").read_text())
SKUS = {p["sku"]: p for p in DATA}
WAREHOUSES = {"SG-Tuas": {"country": "SG", "same_day_cutoff": "14:00", "ships_to": ["SG"]},
              "MY-ShahAlam": {"country": "MY", "same_day_cutoff": "12:00", "ships_to": ["MY", "SG"]}}

mcp = MCPServer("kestrel-inventory")


@mcp.tool()
def list_products(category: str = "") -> list[dict]:
    """List Kestrel products with their SKU, name, category and SGD price. Optional category filter:
    packs, clothing, shelter, accessories, sleep, cooking. Call this first when you only know an item's name."""
    return [{k: p[k] for k in ("sku", "item", "category", "price_sgd")} for p in DATA if not category or p["category"] == category]


@mcp.tool()
def get_stock(sku: str) -> dict:
    """Units in stock for one SKU, per warehouse. Use before promising availability or a delivery date.
    SKUs look like TENT-2P; if you only know the product name, call list_products first."""
    log.info("get_stock %s", sku)
    if sku not in SKUS:
        # A ToolError reaches the model as an is_error result, with this text. Say how to recover.
        raise ToolError(f"Unknown SKU '{sku}'. Call list_products to find valid SKUs.")
    p = SKUS[sku]
    return {"sku": sku, "item": p["item"], "stock": p["stock"], "total": sum(p["stock"].values())}


@mcp.resource("inventory://warehouses")
def warehouses() -> str:
    """Kestrel's warehouses, their same-day cutoff times and where each ships. The host app attaches this as context."""
    return json.dumps(WAREHOUSES, indent=1)


@mcp.prompt()
def restock_plan(sku: str) -> str:
    """A restock-planning template a person picks from a menu, for one SKU."""
    return (f"Draft a restock plan for {sku}. Call get_stock first, read the inventory://warehouses resource, "
            "then propose order quantities per warehouse for the next 30 days with one line of reasoning each.")


if __name__ == "__main__":
    mcp.run(transport="stdio")
