from mcp.server.fastmcp import FastMCP

mcp=FastMCP("HR Leave Management Server")

# Mock employee leave data
EMPLOYEE_LEAVE_DATA = {
    "EMP_81": {
        "casual_leave": 8,
        "sick_leave": 5
    }
}
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("HR Leave Management Server")


# Mock employee leave data
EMPLOYEE_LEAVE_DATA = {
    f"EMP_{i}": {
        "casual_leave": (i % 12) + 1,
        "sick_leave": (i % 10) + 1
    }
    for i in range(1, 101)
}


# Create an MCP tool
@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    """Get an employee's available leave balance."""

    if employee_id not in EMPLOYEE_LEAVE_DATA:
        return {"error": "Employee not found"}

    return {
        "employee_id": employee_id,
        **EMPLOYEE_LEAVE_DATA[employee_id]
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")