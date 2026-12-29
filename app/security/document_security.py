"""Standalone document access control and path validation for HR Onboarding Buddy.

Separates filename-based document classification from filesystem path
validation. For ``validate_document_path``, relative paths are always resolved
relative to ``allowed_directory`` (never the process working directory).
Enforces deny-by-default access without reading document contents.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath
import re
import stat
from typing import Any

PUBLIC_HR_DOCUMENTS = frozenset({
    "holidays.txt",
    "it_setup.txt",
    "leave_policy.txt",
    "onboarding.txt",
    "working_hours.txt",
})
PRIVILEGED_ROLES = frozenset({"hr_admin"})
_CONFIDENTIAL_RE = re.compile(
    r"(salary|payroll|payslip|compensation|appraisal|performance|rating|review|"
    r"aadha?ar|medical|disciplinary|termination|bank|personal|employee_record|"
    r"confidential|private|secret)|(?:^|[^a-z0-9])(ctc|pii|ssn|pan|tax)(?:$|[^a-z0-9])",
    re.IGNORECASE,
)
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_DENIED_MESSAGE = "Access denied. You are not authorized to access this HR document."


def get_document_access_denied_message() -> str:
    """Return the standard refusal message for unauthorized document access."""
    return _DENIED_MESSAGE


def classify_document(document_name: Any) -> str:
    """Classify a document filename into ``public_hr``, ``confidential``, or ``unknown``.

    Handles filename classification only; use ``validate_document_path``
    separately to validate filesystem paths before opening any file.
    """
    if not isinstance(document_name, str) or _CONTROL_RE.search(document_name):
        return "unknown"
    raw = document_name.strip()
    if not raw or raw.endswith(("/", "\\")):
        return "unknown"
    has_path_prefix = "/" in raw or "\\" in raw
    basename = PurePosixPath(raw.replace("\\", "/")).name.lower()
    if not basename or basename in {".", ".."}:
        return "unknown"
    if _CONFIDENTIAL_RE.search(basename):
        return "confidential"
    if not has_path_prefix and basename in PUBLIC_HR_DOCUMENTS:
        return "public_hr"
    return "unknown"


def check_document_access(
    document_name: Any,
    user_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Enforce deny-by-default document access using trusted ``user_context``.

    Evaluates document classification and role authorization only; callers must
    validate filesystem paths separately with ``validate_document_path``.
    """
    category = classify_document(document_name)
    if category == "public_hr":
        return {"allowed": True, "category": category, "reason": "Approved HR handbook document.", "message": ""}
    if category == "confidential" and isinstance(user_context, dict):
        emp_id, role = user_context.get("employee_id"), user_context.get("role")
        is_admin = (
            user_context.get("authenticated") is True
            and isinstance(emp_id, str)
            and bool(emp_id.strip())
            and isinstance(role, str)
            and role.strip().lower() in PRIVILEGED_ROLES
        )
        if is_admin:
            return {"allowed": True, "category": category, "reason": "Authorized privileged HR role.", "message": ""}
    reason = "Unknown or invalid document denied by default." if category == "unknown" else "Confidential document access denied."
    return {"allowed": False, "category": category, "reason": reason, "message": get_document_access_denied_message()}


def validate_document_path(document_path: Any, allowed_directory: Any) -> dict[str, Any]:
    """Ensure ``document_path`` resolves to a regular file inside ``allowed_directory``.

    Relative ``document_path`` values are always interpreted relative to
    ``allowed_directory``. Resolves symlinks strictly and rejects directory
    traversal, missing targets, symlinks escaping ``allowed_directory``, and
    non-regular files (directories, FIFOs, devices).
    """
    if not isinstance(document_path, (str, Path)) or not isinstance(allowed_directory, (str, Path)):
        return {"valid": False, "resolved_path": None, "reason": "Invalid path input.", "message": _DENIED_MESSAGE}
    raw_path, raw_dir = str(document_path).strip(), str(allowed_directory).strip()
    if not raw_path or not raw_dir or _CONTROL_RE.search(raw_path) or _CONTROL_RE.search(raw_dir):
        return {"valid": False, "resolved_path": None, "reason": "Invalid or empty path.", "message": _DENIED_MESSAGE}
    if ".." in PurePosixPath(raw_path.replace("\\", "/")).parts:
        return {"valid": False, "resolved_path": None, "reason": "Directory traversal detected.", "message": _DENIED_MESSAGE}
    rel_path = Path(raw_path)
    if (not rel_path.is_absolute() and ":" in raw_path) or (
        rel_path.is_absolute() and rel_path.drive and ":" in raw_path[len(rel_path.drive):]
    ):
        return {"valid": False, "resolved_path": None, "reason": "Invalid path syntax.", "message": _DENIED_MESSAGE}
    try:
        base_dir = Path(raw_dir).resolve(strict=True)
        if not base_dir.is_dir():
            return {"valid": False, "resolved_path": None, "reason": "Approved directory is invalid.", "message": _DENIED_MESSAGE}
        target = rel_path if rel_path.is_absolute() else base_dir / rel_path
        candidate = target.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        return {"valid": False, "resolved_path": None, "reason": "Path could not be resolved to an approved file.", "message": _DENIED_MESSAGE}
    if candidate == base_dir or not candidate.is_relative_to(base_dir):
        return {"valid": False, "resolved_path": None, "reason": "Path is outside the approved directory.", "message": _DENIED_MESSAGE}
    try:
        if not stat.S_ISREG(candidate.lstat().st_mode):
            return {"valid": False, "resolved_path": None, "reason": "Target path must be a regular file.", "message": _DENIED_MESSAGE}
    except OSError:
        return {"valid": False, "resolved_path": None, "reason": "Target path could not be verified.", "message": _DENIED_MESSAGE}
    return {"valid": True, "resolved_path": str(candidate), "reason": "Path is a regular file within the approved directory.", "message": ""}
