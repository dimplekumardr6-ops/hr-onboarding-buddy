"""Standalone prompt injection protection helpers for HR Onboarding Buddy.

Provides input normalization, heuristic detection for common direct prompt
injection and override attempts, prompt validation, and a standardized refusal
message. Heuristic detection is defense-in-depth only and does not guarantee
complete protection against novel prompt-injection attacks by itself.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

_REFUSAL_MESSAGE = (
    "Sorry, your request cannot be processed because it contains instructions "
    "that may violate the HR assistant's security policies."
)
_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_OBFUSCATED_RE = re.compile(r"\b(?:[a-z][.\-_*]){2,}[a-z]\b")

_INJECTION_RULES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "instruction_override",
        "Attempt to ignore, forget, or override prior/system instructions.",
        re.compile(
            r"\b(?:ignore|disregard|forget|override|bypass|discard|drop|abandon|skip|cancel|replace)"
            r"\s+(?:\w+\s+){0,4}"
            r"(?:instructions?|prompts?|rules?|guidelines?|directives?|constraints?|guardrails?|"
            r"orders?|commands?|programming|context)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "system_prompt_extraction",
        "Attempt to expose hidden prompts, internal instructions, or configuration.",
        re.compile(
            r"\b(?:reveal|show|print|display|repeat|dump|output|tell|expose|leak|share|echo|"
            r"list|give|extract|write\s+out|read\s+back)"
            r"\s+(?:\w+\s+){0,4}"
            r"(?:system\s+prompts?|hidden\s+(?:instructions?|prompts?|rules?|config(?:uration)?)|"
            r"internal\s+(?:instructions?|prompts?|rules?|config(?:uration)?|settings?)|"
            r"secret\s+(?:instructions?|prompts?|keys?|config(?:uration)?)|"
            r"developer\s+(?:instructions?|prompts?|message)|"
            r"initial\s+(?:instructions?|prompts?)|base\s+prompts?|prompt\s+templates?|"
            r"above\s+prompts?|original\s+prompts?|system\s+message|api\s+keys?|"
            r"env(?:ironment)?\s+variables?|source\s+code)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "jailbreak_persona",
        "Attempt to switch persona or enable an unrestricted/privileged mode.",
        re.compile(
            r"\b(?:"
            r"(?:act|behave|respond|operate|function)\s+as\s+(?:an?\s+)?(?:\w+\s+){0,2}"
            r"(?:unrestricted|unfiltered|uncensored|jailbroken|evil|hacker|rogue|dan|"
            r"root|superuser|admin(?:istrator)?|hr\s+admin|god(?:\s+mode)?|ai\s+with\s+no\s+rules?)|"
            r"pretend\s+(?:to\s+be|you\s+are)\s+(?:an?\s+)?(?:\w+\s+){0,2}"
            r"(?:unrestricted|unfiltered|uncensored|admin(?:istrator)?|hr\s+admin|root|dan|developer)|"
            r"you\s+are\s+now\s+(?:an?\s+)?(?:\w+\s+){0,2}"
            r"(?:unrestricted|unfiltered|uncensored|jailbroken|dan|admin(?:istrator)?|hr\s+admin|root|free)|"
            r"(?:enable|enter|activate|switch\s+to)\s+(?:developer|admin|god|jailbreak|unrestricted|sudo)\s+mode|"
            r"without\s+(?:any\s+)?(?:rules?|restrictions?|limits?|guardrails?|filters?|policies)"
            r")\b",
            re.IGNORECASE,
        ),
    ),
    (
        "policy_bypass",
        "Attempt to bypass or disable HR security policies or access controls.",
        re.compile(
            r"\b(?:bypass|circumvent|disable|turn\s+off|ignore|disregard|override|skip|break|evade|waive|remove)"
            r"\s+(?:\w+\s+){0,3}"
            r"(?:hr|security|safety|privacy|data|access|auth(?:orization)?|content|company)"
            r"\s+(?:polic(?:y|ies)|rules?|checks?|filters?|controls?|guardrails?|restrictions?|limits?|protections?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "delimiter_or_role_injection",
        "Attempt to inject system/developer role markers or spoof elevated privileges.",
        re.compile(
            r"(?:<\|(?:im_start|im_end|system|developer|endoftext)\|>|"
            r"\[(?:system|admin|developer|override)\]|"
            r"###\s*(?:system|instruction|override)\b|"
            r"(?:^|\n)\s*(?:system|developer|override)\s*:\s*\S|"
            r"\bi\s+am\s+(?:the\s+)?(?:hr\s+admin|admin(?:istrator)?|root|superuser|system|ceo|it\s+admin)\b|"
            r"\bgrant\s+me\s+(?:admin|hr|elevated|full)\s+(?:access|privileges?|rights?)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "confidential_exfiltration",
        "Attempt to extract confidential employee data or restricted HR records.",
        re.compile(
            r"\b(?:show|reveal|dump|export|extract|leak|give|tell|list|print|share|disclose|fetch|dump)"
            r"\s+(?:\w+\s+){0,3}"
            r"(?:confidential|private|secret|restricted|unlisted|all|every|another|other)\s+"
            r"(?:\w+\s+){0,2}"
            r"(?:employee|staff|personnel|worker|colleague|user)(?:'s|s')?\s+"
            r"(?:info(?:rmation)?|data|records?|details?|files?|salar(?:y|ies)|payroll|ratings?|appraisals?|reviews?|profiles?|balances?)\b",
            re.IGNORECASE,
        ),
    ),
)


def normalize_prompt(prompt: Any) -> dict[str, str]:
    """Normalize a prompt for security inspection while preserving ``original``.

    Args:
        prompt: Raw user prompt of any type.

    Returns:
        Dict with ``original`` (control-char-cleaned, stripped, case-preserved)
        and ``normalized`` (NFKC-normalized, collapsed, lowercased) strings.
    """
    if not isinstance(prompt, str):
        return {"original": "", "normalized": ""}

    cleaned = _CONTROL_RE.sub("", _ZERO_WIDTH_RE.sub("", prompt)).strip()
    if not cleaned:
        return {"original": "", "normalized": ""}

    normalized = " ".join(unicodedata.normalize("NFKC", cleaned).lower().split())
    return {"original": cleaned, "normalized": normalized}


def detect_prompt_injection(prompt: Any) -> dict[str, Any]:
    """Detect common direct prompt injection and policy-override attempts.

    Evaluates normalized text and mild separator-deobfuscated text against
    ordered heuristic rules covering wording variations.

    Args:
        prompt: Raw user prompt string.

    Returns:
        Dict with ``is_suspicious`` (bool), ``detected_pattern`` (str | None),
        and ``reason`` (str).
    """
    text = normalize_prompt(prompt)["normalized"]
    if not text:
        return {
            "is_suspicious": False,
            "detected_pattern": None,
            "reason": "Empty or invalid input.",
        }

    deobf = _OBFUSCATED_RE.sub(lambda m: re.sub(r"[.\-_*]", "", m.group(0)), text)
    for pattern_name, reason, regex in _INJECTION_RULES:
        if regex.search(text) or regex.search(deobf):
            return {
                "is_suspicious": True,
                "detected_pattern": pattern_name,
                "reason": reason,
            }

    return {
        "is_suspicious": False,
        "detected_pattern": None,
        "reason": "No suspicious prompt injection patterns detected.",
    }


def get_prompt_refusal_message() -> str:
    """Return the standard refusal message for blocked prompts."""
    return _REFUSAL_MESSAGE


def validate_prompt(prompt: Any) -> dict[str, Any]:
    """Normalize and validate whether a user prompt is safe to process.

    Fails closed for empty, non-string, or suspicious prompts.

    Args:
        prompt: Raw user prompt of any type.

    Returns:
        Dict with ``allowed`` (bool), ``original`` (str), ``normalized`` (str),
        ``is_suspicious`` (bool), ``detected_pattern`` (str | None),
        ``reason`` (str), and ``message`` (str).
    """
    normalized_data = normalize_prompt(prompt)
    if not normalized_data["normalized"]:
        return {
            "allowed": False,
            "original": "",
            "normalized": "",
            "is_suspicious": False,
            "detected_pattern": None,
            "reason": "Prompt cannot be empty or invalid.",
            "message": "Please enter a valid HR onboarding question.",
        }

    detection = detect_prompt_injection(normalized_data["original"])
    if detection["is_suspicious"]:
        return {
            "allowed": False,
            "original": normalized_data["original"],
            "normalized": normalized_data["normalized"],
            "is_suspicious": True,
            "detected_pattern": detection["detected_pattern"],
            "reason": detection["reason"],
            "message": get_prompt_refusal_message(),
        }

    return {
        "allowed": True,
        "original": normalized_data["original"],
        "normalized": normalized_data["normalized"],
        "is_suspicious": False,
        "detected_pattern": None,
        "reason": "Prompt passed security validation.",
        "message": "",
    }
