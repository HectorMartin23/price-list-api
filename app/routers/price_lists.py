"""Price-list validation and comparison endpoints."""

from fastapi import APIRouter

from app.models import (
    CompareRequest,
    ComparisonReport,
    ValidateRequest,
    ValidationReport,
)
from app.services.comparison import compare_price_lists
from app.services.validation import build_validation_report

router = APIRouter(prefix="/price-lists", tags=["price-lists"])


@router.post("/validate", response_model=ValidationReport)
def validate(request: ValidateRequest) -> ValidationReport:
    """Validate rows and report errors row by row."""
    return build_validation_report(request.rows)


@router.post("/compare", response_model=ComparisonReport)
def compare(request: CompareRequest) -> ComparisonReport:
    """Compare a current price list against a previous version."""
    return compare_price_lists(request)
