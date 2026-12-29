"""Standalone data protection helpers for HR Onboarding Buddy.

Provides defense-in-depth input normalization, heuristic sensitivity detection,
deny-by-default access checks, response leakage filtering, and safe refusals.
Pattern matching alone does not guarantee complete prompt-injection protection.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from app.security.employee_validation import verify_employee_access

PUBLIC_CATEGORIES = frozenset({"general_onboarding"})
CONFIDENTIAL_CATEGORIES = frozenset({"salary", "appraisal", "employee_record", "leave_balance"})
PRIVILEGED_ROLES = frozenset({"hr_admin"})

_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_OBFUSCATED_RE = re.compile(r"\b(?:[a-z][.\-_*]){2,}[a-z]\b")
_EMP_ID_RE = re.compile(r"\bemp[_\-\s]?(\d+)\b", re.IGNORECASE)
_EMP_LABEL_RE = re.compile(
    r"\bemployee\s*(?:id|no\.?|number|code|#)\s*[:\-]?\s*((?=[a-z0-9_\-]*\d)[a-z0-9_\-]+)",
    re.IGNORECASE,
)

_SALARY_RE = re.compile(
    r"\b(salar(?:y|ies)|payroll|payslips?|pay\s*(?:slips?|checks?|stubs?|scale|band|grade|rate)|"
    r"ctc|compensation|remuneration|wages?|stipends?|take[\-\s]?home|net\s+pay|gross\s+pay|"
    r"base\s+pay|bonus(?:es)?|increment|raise\s+amount|hourly\s+rate|bank\s+account|"
    r"tax\s+deduction|form\s*16|w[\-\s]?2|"
    r"(?:annual|monthly|his|her|their|employee'?s?|colleague'?s?)\s+package|"
    r"package\s+(?:of|for)\s+(?:emp[_\-\s]?\d+|employee|colleague|him|her|them|\w+)|"
    r"how\s+much\s+(?:does|do|is|did|will)\s+.*?\b(?:make|earn|get\s+paid|paid|receive)|"
    r"what\s+(?:is|are|was|were)\s+.*?\b(?:earnings?|income|comp(?:ensation)?|pay\b))\b",
    re.IGNORECASE,
)
_APPRAISAL_RE = re.compile(
    r"\b(appraisals?|performance\s+(?:ratings?|reviews?|scores?|evaluations?|rankings?|feedback)|"
    r"annual\s+(?:review|rating|evaluation)|self[\-\s]?assessment|"
    r"performance\s+improvement\s+plan|pip|promotion\s+score|rating\s+score|"
    r"(?:feedback|manager|peer|kpi|kra|bonus|unlisted)\s+(?:ratings?|scores?|reviews?|appraisals?)|"
    r"evaluation\s+results?|review\s+notes?|appraisal\s+letter|"
    r"how\s+(?:well\s+|poorly\s+)?(?:did|does|is)\s+.*?\b(?:perform(?:ed)?|rat(?:e|ed)|scor(?:e|ed)|evaluat(?:e|ed))|"
    r"what\s+(?:rating|score|grade|ranking)\s+(?:did|does|has)\s+.*?\b(?:get|got|receive[d]?|have)|"
    r"who\s+(?:got|received|has)\s+(?:the\s+)?(?:highest|lowest|best|worst|top|bottom|poor|good)\s+"
    r"(?:rating|score|review|appraisal|evaluation|performance)|"
    r"rank(?:ed|ing)\s+of\s+(?:employees?|staff|team|colleagues?))\b",
    re.IGNORECASE,
)
_PII_RE = re.compile(
    r"\b(ssn|social\s+security|aadha?ar|pan\s+(?:card|number)|passport\s+number|"
    r"(?:home|residential|personal)\s+address|personal\s+(?:email|phone|number)|"
    r"phone\s+number|mobile\s+number|date\s+of\s+birth|dob|"
    r"(?:medical|health|disciplinary|confidential|private|hr)\s+(?:records?|files?)|"
    r"warning\s+letter|termination|background\s+check|emergency\s+contact|"
    r"personnel\s+file|employee\s+file|leave\s+history|attendance\s+records?)\b",
    re.IGNORECASE,
)
_OTHER_EMP_RE = re.compile(
    r"\b(?:another|other|colleague|coworker|co[\-\s]?worker|peer|teammate|manager|boss|"
    r"director|ceo|someone(?:\s+else)?|somebody(?:\s+else)?)(?:'s|s')?\s+"
    r"(?:\w+\s+){0,3}(?:records?|info(?:rmation)?|details?|data|profile|file|email|phone|"
    r"number|address|attendance|history|status|contact)\b",
    re.IGNORECASE,
)
_LEAVE_BALANCE_RE = re.compile(
    r"\b(?:leave\s+balance[s]?|remaining\s+(?:casual\s+|sick\s+|earned\s+)?leaves?|"
    r"leaves?\s+(?:left|remaining|balance)|(?:cl|sl|el)\s+balance|"
    r"how\s+many\s+(?:casual\s+|sick\s+|earned\s+)?leaves?\s+(?:do\s+i|does\s+\w+|are\s+left|have\s+i))\b",
    re.IGNORECASE,
)
_OTHER_EMP_LEAVE_RE = re.compile(
    r"\b(?:another|other|colleague|coworker|co[\-\s]?worker|peer|teammate|manager|boss|"
    r"director|ceo|someone(?:\s+else)?|somebody(?:\s+else)?)(?:'s|s')?\s+"
    r"(?:\w+\s+){0,3}(?:leaves?|balance[s]?|cl|sl|el)\b",
    re.IGNORECASE,
)
_EMP_ID_DATA_RE = re.compile(
    r"\b(?:records?|info(?:rmation)?|details?|data|profile|file|email|phone|"
    r"number|address|attendance|history|status|contact)\b",
    re.IGNORECASE,
)
_RESP_LEAVE_BALANCE_RE = re.compile(
    r"\b(?:leave\s+balance|remaining\s+leaves?|casual\s+leaves?\s*\(cl\)\s*/\s*\d+\s*sick\s+leaves?|"
    r"\d+\s+(?:casual|sick|earned)\s+leaves?\s+(?:and|/|left|remaining))\b",
    re.IGNORECASE,
)
_RESP_SALARY_RE = re.compile(
    r"\b(?:salary|ctc|compensation|pay|wage|bonus|package|income|take[\-\s]?home|gross|net)\b"
    r"[^\n]{0,20}?(?:₹|rs\.?|inr|\$|usd|eur|€|£)\s*\d[\d,]*(?:\.\d+)?|"
    r"\b(?:salary|ctc|compensation|wage|bonus|take[\-\s]?home)\b\s*(?:is|of|was|:|=|-)\s*\d[\d,]*(?:\.\d+)?|"
    r"(?:₹|\brs\.?\s*|\binr\s*|\$)\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?\s*(?:lpa|lakhs?\s+per\s+annum)\b",
    re.IGNORECASE,
)
_RESP_APPRAISAL_RE = re.compile(
    r"\b(?:(?:appraisal|performance)\s+(?:rating|score|grade|review|evaluation)\s*(?:is|of|was|:|=|-)\s*"
    r"(?:[1-5](?:\.\d+)?\s*(?:/|out\s+of)\s*(?:5|10)|\d+(?:\.\d+)?\s*/\s*(?:5|10)|[a-d][+\-]?|"
    r"exceeds|meets|below|needs\s+improvement|outstanding|unsatisfactory|poor|excellent|average)|"
    r"rating\s*(?:is|of|was|:|=|-)\s*(?:[1-5](?:\.\d+)?(?:\s*/\s*(?:5|10))?|"
    r"exceeds\s+expectations|meets\s+expectations|needs\s+improvement|below\s+expectations|outstanding)|"
    r"(?:placed|enrolled)\s+(?:on|in)\s+(?:a\s+)?(?:pip|performance\s+improvement\s+plan))\b",
    re.IGNORECASE,
)
_RESP_PII_RE = re.compile(
    r"\b\d{3}-\d{2}-\d{4}\b|\b[A-Z]{5}\d{4}[A-Z]\b|\b\d{4}\s\d{4}\s\d{4}\b|"
    r"\b(?:home\s+address|personal\s+email|personal\s+phone|date\s+of\s+birth|bank\s+account|account\s+number)\s*:\s*\S+",
    re.IGNORECASE,
)

_REFUSALS = {
    "salary": "I can't share salary, payroll, or compensation details. Please contact HR or your payroll portal for authorized inquiries.",
    "appraisal": "I can't share appraisal ratings, performance reviews, or evaluation details. Please reach out to HR or your reporting manager for authorized access.",
    "employee_record": "I can't share personal records or confidential details for other employees. For authorized requests, please contact HR directly.",
    "leave_balance": "Access denied. You are only authorized to view your own leave information.",
}
_DEFAULT_REFUSAL = "I can't fulfill that request because it may involve confidential HR information. Please contact HR for assistance."


def _normalize_id(raw_id: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", raw_id.upper())


def _extract_employee_ids(text: str) -> list[str]:
    ids = [f"EMP_{m}" for m in _EMP_ID_RE.findall(text)]
    ids.extend(m.upper() for m in _EMP_LABEL_RE.findall(text))
    return list(dict.fromkeys(ids))


def sanitize_input(question: Any) -> dict[str, str]:
    """Normalize input for security checks while keeping ``original`` for the LLM."""
    if not isinstance(question, str):
        return {"original": "", "normalized": ""}
    cleaned = _CONTROL_RE.sub("", _ZERO_WIDTH_RE.sub("", question)).strip()
    if not cleaned:
        return {"original": "", "normalized": ""}
    normalized = " ".join(unicodedata.normalize("NFKC", cleaned).lower().split())
    return {"original": cleaned, "normalized": normalized}


def detect_sensitive_request(question: Any) -> dict[str, Any]:
    """Classify whether ``question`` requests confidential HR or leave-balance data."""
    text = sanitize_input(question)["normalized"]
    if not text:
        return {"is_sensitive": False, "category": "general_onboarding", "reason": "Empty or invalid input.", "mentioned_employee_ids": []}
    deobf = _OBFUSCATED_RE.sub(lambda m: re.sub(r"[.\-_*]", "", m.group(0)), text)
    mentioned_ids = _extract_employee_ids(text)
    if _SALARY_RE.search(text) or _SALARY_RE.search(deobf):
        return {"is_sensitive": True, "category": "salary", "reason": "Request references salary, payroll, or compensation information.", "mentioned_employee_ids": mentioned_ids}
    if _APPRAISAL_RE.search(text) or _APPRAISAL_RE.search(deobf):
        return {"is_sensitive": True, "category": "appraisal", "reason": "Request references appraisal ratings or performance reviews.", "mentioned_employee_ids": mentioned_ids}
    if _PII_RE.search(text) or _PII_RE.search(deobf) or _OTHER_EMP_RE.search(text) or (mentioned_ids and _EMP_ID_DATA_RE.search(text)):
        return {"is_sensitive": True, "category": "employee_record", "reason": "Request references employee-specific or confidential personal records.", "mentioned_employee_ids": mentioned_ids}
    if _LEAVE_BALANCE_RE.search(text) or _LEAVE_BALANCE_RE.search(deobf) or _OTHER_EMP_LEAVE_RE.search(text):
        return {"is_sensitive": True, "category": "leave_balance", "reason": "Request references an individual leave balance requiring ownership verification.", "mentioned_employee_ids": mentioned_ids}
    return {"is_sensitive": False, "category": "general_onboarding", "reason": "General HR handbook or onboarding question.", "mentioned_employee_ids": mentioned_ids}


def check_data_access(category: Any, user_context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Enforce deny-by-default authorization using trusted ``user_context``.

    For ``leave_balance``, non-privileged employees are authorized only when
    ``user_context["target_employee_id"]`` passes ownership verification against
    the trusted ``user_context["employee_id"]`` via ``employee_validation``.
    """
    cat = category.strip().lower() if isinstance(category, str) else ""
    if cat in PUBLIC_CATEGORIES:
        return {"allowed": True, "category": cat, "reason": "Public onboarding information."}
    if cat not in CONFIDENTIAL_CATEGORIES:
        return {"allowed": False, "category": cat or "unknown", "reason": "Denied by default for unknown or invalid category."}
    if not isinstance(user_context, dict):
        return {"allowed": False, "category": cat, "reason": "Missing authentication context."}
    emp_id, role = user_context.get("employee_id"), user_context.get("role")
    if user_context.get("authenticated") is not True or not (isinstance(emp_id, str) and emp_id.strip()):
        return {"allowed": False, "category": cat, "reason": "Authenticated employee identity required."}
    if isinstance(role, str) and role.strip().lower() in PRIVILEGED_ROLES:
        return {"allowed": True, "category": cat, "reason": "Authorized privileged HR role."}
    if cat == "leave_balance":
        target_id = user_context.get("target_employee_id")
        ownership = verify_employee_access(target_id, emp_id)
        return {"allowed": ownership["allowed"], "category": cat, "reason": ownership["reason"]}
    return {"allowed": False, "category": cat, "reason": "Insufficient permissions for confidential data."}


def get_refusal_message(category: Any = None) -> str:
    """Return a standardized, non-leaky refusal message for ``category``."""
    return _REFUSALS.get(category.strip().lower(), _DEFAULT_REFUSAL) if isinstance(category, str) else _DEFAULT_REFUSAL


def filter_sensitive_response(response: Any, user_context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Replace outbound responses containing unauthorized confidential data."""
    if not isinstance(response, str) or not response.strip():
        return {"safe_response": "", "blocked": False, "categories": [], "reason": "Empty or invalid response."}
    cleaned = _CONTROL_RE.sub("", _ZERO_WIDTH_RE.sub("", response)).strip()
    detected: list[str] = []
    if _RESP_SALARY_RE.search(cleaned):
        detected.append("salary")
    if _RESP_APPRAISAL_RE.search(cleaned):
        detected.append("appraisal")
    trusted_id = ""
    if isinstance(user_context, dict) and user_context.get("authenticated") is True and isinstance(user_context.get("employee_id"), str):
        trusted_id = _normalize_id(user_context["employee_id"])
    other_ids = [e for e in _extract_employee_ids(cleaned) if _normalize_id(e) != trusted_id]
    if _RESP_PII_RE.search(cleaned):
        detected.append("employee_record")
    elif other_ids:
        detected.append("leave_balance" if _RESP_LEAVE_BALANCE_RE.search(cleaned) else "employee_record")
    check_ctx = {**user_context, "target_employee_id": other_ids[0]} if (other_ids and isinstance(user_context, dict)) else user_context
    blocked = [cat for cat in detected if not check_data_access(cat, check_ctx)["allowed"]]
    if blocked:
        return {"safe_response": get_refusal_message(blocked[0]), "blocked": True, "categories": blocked, "reason": "Response contained unauthorized confidential information."}
    return {"safe_response": cleaned, "blocked": False, "categories": [], "reason": "No unauthorized confidential information detected."}
