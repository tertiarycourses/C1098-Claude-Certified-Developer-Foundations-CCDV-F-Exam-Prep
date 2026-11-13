"""Lab 8.3 · A Kestrel Outfitters MCP server (Python mcp 2.x, stdio transport).

It exposes the three MCP primitives:
  tools      list_products, check_stock, lookup_order   (the MODEL decides when to call them)
  resource   kestrel://policy                            (the APPLICATION attaches it as context)
  prompt     refund_reply                                (the USER picks it, e.g. as a slash command)

You don't run this file by hand: an MCP client (client.py, Claude Code, the Agent SDK) starts it as a
subprocess and talks JSON-RPC over its stdin and stdout.
"""
import json
import logging
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

HERE = Path(__file__).resolve().parent
DATA = HERE.parent.parent / "data"                     # labs/data: the shared Kestrel files
INVENTORY = json.loads((HERE / "inventory.json").read_text())
ORDERS = {o["id"]: o for o in json.loads((DATA / "orders.json").read_text())}

# On stdio, stdout carries the protocol. Log to stderr, and never print() to stdout.
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="[kestrel-mcp] %(message)s")
log = logging.getLogger("kestrel")

mcp = MCPServer("kestrel", instructions="Kestrel Outfitters inventory and orders. Read-only.")


# ---------------------------------------------------------------- tools (model-controlled)
@mcp.tool()
def list_products() -> dict:
    """List every Kestrel product SKU with its name and price in SGD.
    Use this first when you don't know a product's SKU."""
    return {sku: {"name": p["name"], "price": p["price"]} for sku, p in INVENTORY.items()}


@mcp.tool()
def check_stock(sku: str) -> dict:
    """Units in stock per warehouse (Singapore, Kuala Lumpur) for one product SKU, such as TENT-2P.
    Use this when a customer asks whether an item is available."""
    log.info("check_stock(%s)", sku)
    if sku not in INVENTORY:
        # ToolError comes back to the model as a result with isError: true, so it can recover.
        raise ToolError(f"Unknown SKU '{sku}'. Call list_products to see valid SKUs, then try again.")
    p = INVENTORY[sku]
    return {"sku": sku, "name": p["name"], "stock": p["stock"], "total": sum(p["stock"].values())}


@mcp.tool()
def lookup_order(order_id: str) -> dict:
    """One order by its id (format K-5001): item, amount in SGD, status and delivery date.
    Use this when a message mentions an order id. It does not change the order."""
    log.info("lookup_order(%s)", order_id)
    if order_id not in ORDERS:
        raise ToolError(f"No order '{order_id}'. Order ids look like K-5001; ask the customer to check the receipt.")
    return ORDERS[order_id]


# ---------------------------------------------------------------- resource (application-controlled)
@mcp.resource("kestrel://policy", name="support-policy", mime_type="text/markdown")
def policy() -> str:
    """The Kestrel support policy: refund limits, identity checks, personal data rules."""
    return (DATA / "policy.md").read_text()


# ---------------------------------------------------------------- prompt (user-controlled)
@mcp.prompt()
def refund_reply(order_id: str) -> str:
    """A template for replying to a refund request about one order."""
    return (f"Write a short, polite reply to a customer asking for a refund on order {order_id}. "
            "Look the order up first, follow the support policy (kestrel://policy), and never promise "
            "a refund above SGD 200: say a supervisor will review it.")


if __name__ == "__main__":
    log.info("starting on stdio")
    mcp.run(transport="stdio")
