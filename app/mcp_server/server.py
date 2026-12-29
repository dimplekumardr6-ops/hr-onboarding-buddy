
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
    """Get the authenticated employee's leave balance."""

    # Demo identity; replace with trusted backend identity later.
    authenticated_employee_id = "EMP_81"

    if employee_id != authenticated_employee_id:
        return {
            "error": "Access denied. You cannot view another employee's leave balance."
        }

    if employee_id not in EMPLOYEE_LEAVE_DATA:
        return {"error": "Employee not found"}

    return {
        "employee_id": employee_id,
        **EMPLOYEE_LEAVE_DATA[employee_id]
    }



if __name__ == "__main__":
    mcp.run(transport="stdio")