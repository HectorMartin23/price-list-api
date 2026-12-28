"""Comparison logic between two price-list versions."""

from app.models import CompareRequest, ComparisonReport, PriceChange
from app.services.validation import validate_rows


def compare_price_lists(request: CompareRequest) -> ComparisonReport:
    """Compare current prices against a previous version.

    Increases at or above ``threshold_percent`` are flagged for review.
    SKUs only in the current version are reported as new; SKUs only in the
    previous version are reported as discontinued.
    """
    previous, previous_errors = validate_rows(request.previous)
    current, current_errors = validate_rows(request.current)

    changes: list[PriceChange] = []
    for sku in sorted(previous.keys() & current.keys()):
        old_price = previous[sku].price
        new_price = current[sku].price
        # Both prices are validated as present and greater than zero.
        change_percent = round((new_price - old_price) / old_price * 100, 2)
        changes.append(
            PriceChange(
                sku=sku,
                previous_price=old_price,
                current_price=new_price,
                change_percent=change_percent,
                flagged=change_percent >= request.threshold_percent,
            )
        )

    return ComparisonReport(
        threshold_percent=request.threshold_percent,
        changes=changes,
        flagged_increases=[change for change in changes if change.flagged],
        new_skus=sorted(current.keys() - previous.keys()),
        discontinued_skus=sorted(previous.keys() - current.keys()),
        errors=previous_errors + current_errors,
    )
