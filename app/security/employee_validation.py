"""Standalone employee ID validation and ownership enforcement helpers.

Intended to guard read-only HR tools (such as the mock MCP leave-balance tool)
so an authenticated employee can only query their own leave information.
Callers must supply ``authenticated_employee_id`` from a trusted authentication
layer—never from the user's message text. Note that these functions validate
identifier format and ownership only; they do not verify whether an employee
exists in a database or directory.
"""

from __future__ import annotations

import hmac
import re
from typing import Any

# ASCII digits only (\d would accept Unicode numerals); bounded length prevents abuse.
_EMPLOYEE_ID_RE = re.compile(r"EMP_[0-9]{1,10}")
_ACCESS_DENIED_MESSAGE = "Access denied. You are only authorized to view your own leave information."
_FORBIDDEN_CHARS_RE = re.compile(r"[\x00-\x08\x0a-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2060\ufeff]")


def validate_employee_id(employee_id: Any) -> dict[str, Any]:
    """Validate that ``employee_id`` matches the canonical ``EMP_<digits>`` format.

    Performs format validation only; does not verify existence in a database.

    Args:
        employee_id: Candidate employee identifier of any type.

    Returns:
        Dict with ``valid`` (bool), ``employee_id`` (normalized uppercase ID or
        ``None``), and ``reason`` (str).
    """
    if not isinstance(employee_id, str):
        return {"valid": False, "employee_id": None, "reason": "Employee ID must be a string."}

    if _FORBIDDEN_CHARS_RE.search(employee_id):
        return {"valid": False, "employee_id": None, "reason": "Employee ID contains invalid control characters."}

    candidate = employee_id.strip(" \t").upper()
    if not candidate:
        return {"valid": False, "employee_id": None, "reason": "Employee ID cannot be empty."}

    if not _EMPLOYEE_ID_RE.fullmatch(candidate):
        return {
            "valid": False,
            "employee_id": None,
            "reason": "Employee ID must match the format EMP_<digits> (1 to 10 ASCII digits).",
        }

    return {"valid": True, "employee_id": candidate, "reason": "Valid employee ID format."}


def get_access_denied_message() -> str:
    """Return the standard authorization refusal message for leave requests."""
    return _ACCESS_DENIED_MESSAGE


def verify_employee_access(
    requested_employee_id: Any,
    authenticated_employee_id: Any,
) -> dict[str, Any]:
    """Enforce ownership so an employee can only access their own records.

    Both arguments are validated strictly and compared using constant-time
    equality. Fails closed on missing, malformed, or mismatched IDs.

    Args:
        requested_employee_id: Employee ID targeted by the request/tool call.
        authenticated_employee_id: Verified employee ID from trusted auth context.

    Returns:
        Dict with ``allowed`` (bool), ``requested_employee_id``,
        ``authenticated_employee_id``, ``reason`` (str), and ``message`` (str).
    """
    auth_result = validate_employee_id(authenticated_employee_id)
    if not auth_result["valid"]:
        return {
            "allowed": False,
            "requested_employee_id": None,
            "authenticated_employee_id": None,
            "reason": "Invalid or missing authenticated employee identity.",
            "message": get_access_denied_message(),
        }

    req_result = validate_employee_id(requested_employee_id)
    if not req_result["valid"]:
        return {
            "allowed": False,
            "requested_employee_id": None,
            "authenticated_employee_id": auth_result["employee_id"],
            "reason": "Invalid or missing requested employee ID.",
            "message": get_access_denied_message(),
        }

    req_id = req_result["employee_id"]
    auth_id = auth_result["employee_id"]
    if not hmac.compare_digest(req_id, auth_id):
        return {
            "allowed": False,
            "requested_employee_id": req_id,
            "authenticated_employee_id": auth_id,
            "reason": "Requested employee ID does not match authenticated identity.",
            "message": get_access_denied_message(),
        }

    return {
        "allowed": True,
        "requested_employee_id": req_id,
        "authenticated_employee_id": auth_id,
        "reason": "Employee ownership verified.",
        "message": "",
    }
