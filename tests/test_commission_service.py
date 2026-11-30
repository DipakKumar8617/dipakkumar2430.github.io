from decimal import Decimal

import pytest

from backend.app.commission_service import _commission_for, _money


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("100", Decimal("100.00")),
        ("10.005", Decimal("10.01")),
        ("10.004", Decimal("10.00")),
        (Decimal("0.01"), Decimal("0.01")),
    ],
)
def test_money_normalizes_to_two_decimal_places(raw, expected):
    assert _money(raw) == expected


@pytest.mark.parametrize("raw", ["0", "-1", "NaN", "Infinity", "-Infinity", "invalid"])
def test_money_rejects_non_positive_or_invalid_amounts(raw):
    with pytest.raises((ValueError, ArithmeticError)):
        _money(raw)


@pytest.mark.parametrize(
    ("basis", "rate_bps", "expected"),
    [
        ("1000.00", 500, Decimal("50.00")),
        ("1234.56", 500, Decimal("61.73")),
        ("100.00", 10000, Decimal("100.00")),
        ("999.99", 0, Decimal("0.00")),
        ("0.05", 1000, Decimal("0.01")),
    ],
)
def test_commission_calculation_uses_basis_points_and_half_up_rounding(
    basis, rate_bps, expected
):
    assert _commission_for(Decimal(basis), rate_bps) == expected
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

from backend.app.commission_service import accrue_verified_capture


def test_capture_accrual_uses_verified_capture_and_effective_rule_timestamp():
    db = MagicMock()
    captured_at = datetime(2026, 12, 15, 10, 30)

    source = SimpleNamespace(
        id=11,
        entry_type="capture",
        payment_attempt_id=22,
        amount=Decimal("1000.00"),
        currency="INR",
        created_at=captured_at,
    )
    payment = SimpleNamespace(id=22, booking_id=33)
    booking = SimpleNamespace(id=33, transaction_id=44)
    transaction = SimpleNamespace(id=44, channel_partner_account_id=55)
    rule = SimpleNamespace(id=66, rate_bps=500)

    db.scalar.side_effect = [
        source, None, payment, booking, transaction, rule
    ]

    result = accrue_verified_capture(db, source.id)

    assert result.entry_type == "accrual"
    assert result.channel_partner_account_id == 55
    assert result.transaction_id == 44
    assert result.payment_attempt_id == 22
    assert result.source_payment_ledger_entry_id == 11
    assert result.commission_rule_id == 66
    assert result.basis_amount == Decimal("1000.00")
    assert result.amount == Decimal("50.00")
    assert result.approval_status == "pending"

    rule_query = db.scalar.call_args_list[-1].args[0]
    assert captured_at in rule_query.compile().params.values()
    db.flush.assert_called_once()


def test_capture_accrual_replay_returns_existing_entry():
    db = MagicMock()
    source = SimpleNamespace(id=11, entry_type="capture")
    existing = SimpleNamespace(id=99, entry_type="accrual")
    db.scalar.side_effect = [source, existing]

    result = accrue_verified_capture(db, source.id)

    assert result is existing
    db.add.assert_not_called()
    db.flush.assert_not_called()


def test_capture_accrual_rejects_non_capture_ledger_entry():
    db = MagicMock()
    db.scalar.return_value = SimpleNamespace(
        id=12, entry_type="refund"
    )

    with pytest.raises(ValueError, match="capture"):
        accrue_verified_capture(db, 12)

    db.add.assert_not_called()
    db.flush.assert_not_called()

from types import SimpleNamespace
from unittest.mock import MagicMock

from backend.app.commission_service import review_commission


def test_review_decision_propagates_to_existing_reversals():
    db = MagicMock()
    entry = SimpleNamespace(
        id=10,
        entry_type="accrual",
        approval_status="pending",
        reviewed_by_account_id=None,
        reviewed_at=None,
        review_note=None,
    )
    reversal = SimpleNamespace(
        approval_status="pending",
        reviewed_by_account_id=None,
        reviewed_at=None,
    )
    db.scalar.return_value = entry
    db.scalars.return_value.all.return_value = [reversal]

    result = review_commission(
        db,
        entry_id=10,
        admin_account_id=7,
        decision="rejected",
        note="  Supporting documents were insufficient.  ",
    )

    assert result is entry
    assert entry.approval_status == "rejected"
    assert entry.reviewed_by_account_id == 7
    assert entry.review_note == "Supporting documents were insufficient."
    assert reversal.approval_status == "rejected"
    assert reversal.reviewed_by_account_id == 7
    assert reversal.reviewed_at == entry.reviewed_at
    db.flush.assert_called_once()


def test_review_commission_rejects_already_reviewed_entry():
    db = MagicMock()
    db.scalar.return_value = SimpleNamespace(
        id=10,
        entry_type="accrual",
        approval_status="approved",
    )

    with pytest.raises(ValueError, match="already been reviewed"):
        review_commission(
            db,
            entry_id=10,
            admin_account_id=7,
            decision="rejected",
        )

    db.flush.assert_not_called()


def test_review_commission_rejects_refund_reversal():
    db = MagicMock()
    db.scalar.return_value = SimpleNamespace(
        id=11,
        entry_type="reversal",
        approval_status="pending",
    )

    with pytest.raises(ValueError, match="Only accrual"):
        review_commission(
            db,
            entry_id=11,
            admin_account_id=7,
            decision="approved",
        )

    db.flush.assert_not_called()
