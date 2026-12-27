from mcp.server.mcpserver import MCPServer

mcp = MCPServer("dealership")

@mcp.tool()
def search_inventory(model: str) -> str:
    """Find how many cars of a model are in stock."""
    stock = {"Model 3": 4, "Model Y": 7, "Cybertruck": 2}
    return f"{model}: {stock.get(model, 0)} in stock"

@mcp.tool()
def get_delivery_status(order_id: str) -> str:
    """Look up the delivery status of a customer order by its ID."""
    orders = {"RN101": "Model 3, delivery Jan 8", "RN102": "Cybertruck, in transit"}
    return orders.get(order_id, "Order not found")

@mcp.tool()
def list_open_leads(status: str) -> str:
    """List sales leads by status: new, test_drive or negotiating."""
    leads = {"new": ["Anna (Model Y)"], "test_drive": ["Jonas (Model 3)"], "negotiating": ["Lea (Cybertruck)"]}
    return ", ".join(leads.get(status, [])) or "No leads"


if __name__ == "__main__":
    mcp.run()