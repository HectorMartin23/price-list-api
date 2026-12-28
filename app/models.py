"""Pydantic models for requests and responses.

Models are intentionally permissive on input rows so that invalid rows can be
reported individually instead of rejecting the whole request.
"""

from pydantic import BaseModel, Field


class PriceRow(BaseModel):
    """One raw price-list row as received from the client."""

    sku: str | None = None
    name: str | None = None
    price: float | None = None
    currency: str | None = "EUR"


class ValidateRequest(BaseModel):
    """Request body for price-list validation."""

    rows: list[PriceRow] = Field(default_factory=list)


class CompareRequest(BaseModel):
    """Request body for comparing two price-list versions."""

    previous: list[PriceRow] = Field(default_factory=list)
    current: list[PriceRow] = Field(default_factory=list)
    threshold_percent: float = 5.0


class RowError(BaseModel):
    """Validation error tied to a specific input row."""

    row: int
    sku: str | None
    message: str


class ValidationReport(BaseModel):
    """Result of validating a price list."""

    total_rows: int
    valid_rows: int
    errors: list[RowError]


class PriceChange(BaseModel):
    """Price movement for a SKU present in both versions."""

    sku: str
    previous_price: float
    current_price: float
    change_percent: float
    flagged: bool


class ComparisonReport(BaseModel):
    """Result of comparing two price-list versions."""

    threshold_percent: float
    changes: list[PriceChange]
    flagged_increases: list[PriceChange]
    new_skus: list[str]
    discontinued_skus: list[str]
    errors: list[RowError]
