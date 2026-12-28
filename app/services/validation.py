"""Validation rules for price-list rows."""

from app.models import PriceRow, RowError, ValidationReport

SUPPORTED_CURRENCIES = {"EUR", "USD", "GBP"}


def validate_rows(rows: list[PriceRow]) -> tuple[dict[str, PriceRow], list[RowError]]:
    """Validate rows and return the valid ones keyed by SKU plus row errors.

    A row is valid when it has a non-empty SKU, a price greater than zero, a
    supported currency and a SKU that has not appeared before. Invalid rows
    are reported, never silently corrected or invented.
    """
    valid: dict[str, PriceRow] = {}
    errors: list[RowError] = []

    for index, row in enumerate(rows, start=1):
        sku = (row.sku or "").strip()
        if not sku:
            errors.append(RowError(row=index, sku=row.sku, message="SKU is required."))
            continue
        if row.price is None or row.price <= 0:
            errors.append(
                RowError(row=index, sku=sku, message="Price must be greater than zero.")
            )
            continue
        currency = (row.currency or "EUR").strip().upper()
        if currency not in SUPPORTED_CURRENCIES:
            errors.append(
                RowError(
                    row=index,
                    sku=sku,
                    message=f"Unsupported currency: {currency}.",
                )
            )
            continue
        if sku in valid:
            errors.append(
                RowError(row=index, sku=sku, message="Duplicate SKU in price list.")
            )
            continue
        valid[sku] = row.model_copy(update={"sku": sku, "currency": currency})

    return valid, errors


def build_validation_report(rows: list[PriceRow]) -> ValidationReport:
    """Build a validation report for a list of rows."""
    valid, errors = validate_rows(rows)
    return ValidationReport(
        total_rows=len(rows),
        valid_rows=len(valid),
        errors=errors,
    )
