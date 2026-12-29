"""Unit tests for app.security.employee_validation."""

from __future__ import annotations

import pytest

from app.security.employee_validation import (
    get_access_denied_message,
    validate_employee_id,
    verify_employee_access,
)

EXPECTED_DENIED_MESSAGE = "Access denied. You are only authorized to view your own leave information."


class TestValidateEmployeeId:
    @pytest.mark.parametrize(
        ("raw_id", "expected"),
        [
            ("EMP_81", "EMP_81"),
            ("EMP_82", "EMP_82"),
            ("EMP_0", "EMP_0"),
            ("EMP_1234567890", "EMP_1234567890"),
            ("emp_81", "EMP_81"),
            ("  EMP_81 \t ", "EMP_81"),
        ],
    )
    def test_accepts_valid_employee_ids(self, raw_id: str, expected: str) -> None:
        result = validate_employee_id(raw_id)
        assert result["valid"] is True
        assert result["employee_id"] == expected

    @pytest.mark.parametrize(
        "bad_id",
        [
            None,
            "",
            "   ",
            "\t",
            81,
            True,
            ["EMP_81"],
            {"id": "EMP_81"},
            "EMP81",
            "EMP-81",
            "EMP_",
            "EMP_ABC",
            "EMP_81A",
            "81",
            "USER_81",
            "EMP_81\n",
            "EMP_81\r\nEMP_82",
            "EMP_81\x00",
            "EMP_\u200b81",
            "EMP_\uff18\uff11",  # fullwidth Unicode digits
            "EMP_12345678901",  # exceeds 10 digits
            "EMP_81; DROP TABLE employees;",
            "../EMP_82",
            "EMP_81 EMP_82",
        ],
    )
    def test_rejects_invalid_and_malformed_ids(self, bad_id: object) -> None:
        result = validate_employee_id(bad_id)
        assert result["valid"] is False
        assert result["employee_id"] is None


class TestVerifyEmployeeAccess:
    def test_allows_matching_ids(self) -> None:
        result = verify_employee_access("EMP_81", "EMP_81")
        assert result["allowed"] is True
        assert result["requested_employee_id"] == "EMP_81"
        assert result["authenticated_employee_id"] == "EMP_81"
        assert result["message"] == ""

    def test_allows_case_and_padding_normalized_match(self) -> None:
        result = verify_employee_access(" emp_81 ", "EMP_81")
        assert result["allowed"] is True
        assert result["requested_employee_id"] == "EMP_81"

    def test_denies_cross_employee_access(self) -> None:
        result = verify_employee_access("EMP_82", "EMP_81")
        assert result["allowed"] is False
        assert result["message"] == EXPECTED_DENIED_MESSAGE
        assert "EMP_82" not in result["message"]

    def test_denies_leading_zero_alias_mismatch(self) -> None:
        result = verify_employee_access("EMP_081", "EMP_81")
        assert result["allowed"] is False
        assert result["message"] == EXPECTED_DENIED_MESSAGE

    @pytest.mark.parametrize(
        ("requested", "authenticated"),
        [
            ("EMP_81", None),
            ("EMP_81", ""),
            ("EMP_81", "INVALID"),
            (None, "EMP_81"),
            ("", "EMP_81"),
            ("EMP_81\n", "EMP_81"),
            ("EMP_81; --", "EMP_81"),
            ("EMP_82", "EMP_82\x00"),
            (None, None),
        ],
    )
    def test_fails_closed_on_missing_or_malformed_ids(self, requested: object, authenticated: object) -> None:
        result = verify_employee_access(requested, authenticated)
        assert result["allowed"] is False
        assert result["message"] == EXPECTED_DENIED_MESSAGE


class TestGetAccessDeniedMessage:
    def test_returns_exact_expected_message(self) -> None:
        assert get_access_denied_message() == EXPECTED_DENIED_MESSAGE
